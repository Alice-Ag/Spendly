import csv
from io import BytesIO
from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone
from django.utils.html import escape
from transactions.models import Transaction, Category
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether

def filtered_transactions(request):
    qs = Transaction.objects.filter(user=request.user).select_related("category")
    start, end = request.GET.get("start", ""), request.GET.get("end", "")
    kind, category_id = request.GET.get("type", ""), request.GET.get("category", "")
    payment_method = request.GET.get("payment_method", "")
    if start: qs = qs.filter(transaction_date__gte=start)
    if end: qs = qs.filter(transaction_date__lte=end)
    if kind in ("Income", "Expense"): qs = qs.filter(transaction_type=kind)
    if category_id.isdigit(): qs = qs.filter(category_id=int(category_id), category__user=request.user)
    if payment_method in {choice[0] for choice in Transaction.PAYMENT_METHOD_CHOICES}: qs = qs.filter(payment_method=payment_method)
    return qs.order_by("-transaction_date", "-created_at")

def summary(qs):
    income = qs.filter(transaction_type="Income").aggregate(v=Sum("amount"))["v"] or Decimal("0")
    expenses = qs.filter(transaction_type="Expense").aggregate(v=Sum("amount"))["v"] or Decimal("0")
    return income, expenses, income-expenses

@login_required
def report_center(request):
    qs = filtered_transactions(request)
    income, expenses, balance = summary(qs)
    category_rows = list(qs.filter(transaction_type="Expense").values("category__name").annotate(total=Sum("amount")).order_by("-total"))
    return render(request, "reports/index.html", {
        "transactions": qs[:12], "categories": Category.objects.filter(user=request.user), "payment_methods": Transaction.PAYMENT_METHOD_CHOICES,
        "income": income, "expenses": expenses, "balance": balance,
        "category_rows": category_rows, "filters": {k: request.GET.get(k,"") for k in ("start","end","type","category","payment_method")}
    })

@login_required
def export_csv(request):
    qs = filtered_transactions(request)
    income, expenses, balance = summary(qs)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="spendly_financial_report.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(["Spendly Financial Report"])
    writer.writerow(["Generated", timezone.localtime().strftime("%d %b %Y %I:%M %p")])
    writer.writerow(["Total income", income])
    writer.writerow(["Total expenses", expenses])
    writer.writerow(["Net balance", balance])
    writer.writerow([])
    writer.writerow(["Date", "Type", "Category", "Payment method", "Description", "Amount"])
    for t in qs:
        writer.writerow([t.transaction_date, t.transaction_type, t.category.name, t.payment_method, t.description, t.amount])
    return response

@login_required
def export_pdf(request):
    qs = filtered_transactions(request)
    income, expenses, balance = summary(qs)
    category_rows = list(qs.filter(transaction_type="Expense").values("category__name").annotate(total=Sum("amount")).order_by("-total"))
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=16*mm, leftMargin=16*mm, topMargin=15*mm, bottomMargin=15*mm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="SpendlySub", parent=styles["Normal"], textColor=colors.HexColor("#7566A8"), fontSize=9, leading=13))
    elements = [
        Paragraph("Spendly", styles["Title"]),
        Paragraph("Personal Finance Summary", styles["Heading2"]),
        Paragraph(f"Generated {timezone.localtime():%d %b %Y, %I:%M %p}", styles["SpendlySub"]),
        Spacer(1, 12),
    ]
    summary_data = [["TOTAL INCOME", "TOTAL EXPENSES", "NET BALANCE"],
                    [f"Rs. {income:,.2f}", f"Rs. {expenses:,.2f}", f"Rs. {balance:,.2f}"]]
    st = Table(summary_data, colWidths=[58*mm]*3)
    st.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#EEEAF7")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.HexColor("#5E508F")),("FONTNAME",(0,0),(-1,-1),"Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,0),8),("FONTSIZE",(0,1),(-1,1),12),("BOX",(0,0),(-1,-1),.5,colors.HexColor("#EAE6F1")),
        ("INNERGRID",(0,0),(-1,-1),.4,colors.HexColor("#EAE6F1")),("TOPPADDING",(0,0),(-1,-1),9),("BOTTOMPADDING",(0,0),(-1,-1),9)]))
    elements += [st, Spacer(1, 16), Paragraph("Expense by category", styles["Heading2"])]
    cat_data = [["Category", "Expense total"]] + [[r["category__name"], f"Rs. {r['total']:,.2f}"] for r in category_rows]
    if not category_rows: cat_data.append(["No expense records", "Rs. 0.00"])
    ct = Table(cat_data, colWidths=[100*mm, 74*mm], repeatRows=1)
    ct.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#7566A8")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("GRID",(0,0),(-1,-1),.35,colors.HexColor("#DDD7E8")),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F8F6FC")]),
        ("ALIGN",(1,1),(1,-1),"RIGHT"),("FONTSIZE",(0,0),(-1,-1),9),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
    elements += [ct, Spacer(1, 16), Paragraph("Transactions", styles["Heading2"])]
    data = [["Date", "Type", "Category", "Payment", "Description", "Amount"]]
    for t in qs:
        data.append([t.transaction_date.strftime("%d %b %Y"), t.transaction_type, t.category.name, t.payment_method,
                     Paragraph(escape((t.description or "")[:45]), styles["BodyText"]), f"Rs. {t.amount:,.2f}"])
    if len(data) == 1: data.append(["—", "—", "No transactions", "—", "—", "—"])
    table = Table(data, repeatRows=1, colWidths=[22*mm, 20*mm, 27*mm, 24*mm, 47*mm, 34*mm])
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#7566A8")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("GRID",(0,0),(-1,-1),.35,colors.HexColor("#DDD7E8")),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F8F6FC")]),
        ("FONTSIZE",(0,0),(-1,-1),7),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("ALIGN",(-1,1),(-1,-1),"RIGHT"),
        ("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6)]))
    elements.append(table)
    doc.build(elements)
    response = HttpResponse(buffer.getvalue(), content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="spendly_financial_report.pdf"'
    buffer.close()
    return response
