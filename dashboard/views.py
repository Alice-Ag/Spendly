from datetime import date, timedelta
from decimal import Decimal
from calendar import monthrange
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q
from django.db.models.functions import TruncDay
from django.shortcuts import render
from transactions.models import Transaction
from budgets.models import Budget
from goals.models import SavingsGoal

def previous_month(month, year):
    return (12, year - 1) if month == 1 else (month - 1, year)

@login_required
def dashboard(request):
    today = date.today()
    try:
        month = int(request.GET.get("month", today.month))
        year = int(request.GET.get("year", today.year))
        if not 1 <= month <= 12 or not 2000 <= year <= 2100:
            raise ValueError
    except (TypeError, ValueError):
        month, year = today.month, today.year

    month_qs = Transaction.objects.filter(user=request.user,
        transaction_date__year=year, transaction_date__month=month)
    income = month_qs.filter(transaction_type="Income").aggregate(v=Sum("amount"))["v"] or Decimal("0")
    expenses = month_qs.filter(transaction_type="Expense").aggregate(v=Sum("amount"))["v"] or Decimal("0")
    balance = income - expenses

    pm, py = previous_month(month, year)
    previous_qs = Transaction.objects.filter(user=request.user,
        transaction_date__year=py, transaction_date__month=pm)
    prev_income = previous_qs.filter(transaction_type="Income").aggregate(v=Sum("amount"))["v"] or Decimal("0")
    prev_expenses = previous_qs.filter(transaction_type="Expense").aggregate(v=Sum("amount"))["v"] or Decimal("0")
    prev_balance = prev_income - prev_expenses

    category_rows = list(month_qs.filter(transaction_type="Expense")
        .values("category_id", "category__name").annotate(total=Sum("amount")).order_by("-total"))
    previous_category_rows = list(previous_qs.filter(transaction_type="Expense").values("category_id", "category__name").annotate(total=Sum("amount")))
    previous_category_map = {r["category_id"]: r["total"] for r in previous_category_rows}
    spending_insights = []
    for row in category_rows:
        previous_total = previous_category_map.get(row["category_id"], Decimal("0")) if "category_id" in row else Decimal("0")
        if previous_total > 0 and row["total"] >= previous_total * Decimal("1.30"):
            increase = float((row["total"] - previous_total) / previous_total * 100)
            spending_insights.append({"category": row["category__name"], "increase": increase, "current": row["total"], "previous": previous_total})
    daily_rows = list(month_qs.annotate(day=TruncDay("transaction_date"))
        .values("day").annotate(income=Sum("amount", filter=Q(transaction_type="Income")),
                                expenses=Sum("amount", filter=Q(transaction_type="Expense")))
        .order_by("day"))
    days_in_month = monthrange(year, month)[1]
    daily_map = {r["day"].day: r for r in daily_rows}
    trend_labels = list(range(1, days_in_month + 1))
    trend_income = [float(daily_map[d]["income"] or 0) if d in daily_map else 0 for d in trend_labels]
    trend_expenses = [float(daily_map[d]["expenses"] or 0) if d in daily_map else 0 for d in trend_labels]

    recent = Transaction.objects.filter(user=request.user).select_related("category")[:7]
    budget_rows = []
    alerts = []
    for budget in Budget.objects.filter(user=request.user, month=month, year=year).select_related("category"):
        spent = month_qs.filter(category=budget.category, transaction_type="Expense").aggregate(v=Sum("amount"))["v"] or Decimal("0")
        pct = float(spent / budget.amount * 100) if budget.amount else 0
        budget_rows.append({"budget": budget, "spent": spent, "remaining": budget.amount-spent, "percent": pct})
        if pct >= 100:
            alerts.append(f"{budget.category.name}: budget exceeded.")
        elif pct >= 80:
            alerts.append(f"{budget.category.name}: {pct:.0f}% of budget used.")

    def change(current, previous):
        if previous == 0:
            return None if current == 0 else "New"
        return float((current - previous) / previous * 100)

    context = {
        "month": month, "year": year, "month_options": [(i, date(2000, i, 1).strftime("%B")) for i in range(1, 13)], "income": income, "expenses": expenses,
        "balance": balance, "savings_rate": float(balance/income*100) if income else 0,
        "recent": recent, "category_rows": category_rows, "budget_rows": budget_rows,
        "alerts": alerts, "spending_insights": spending_insights[:3],
        "top_category": category_rows[0] if category_rows else None,
        "average_daily_expense": expenses / Decimal(str(max(1, min(today.day if (year == today.year and month == today.month) else days_in_month, days_in_month)))),
        "savings_goals": SavingsGoal.objects.filter(user=request.user, is_completed=False)[:3],
        "prev_income": prev_income, "prev_expenses": prev_expenses,
        "prev_balance": prev_balance, "income_change": change(income, prev_income),
        "expense_change": change(expenses, prev_expenses), "balance_change": change(balance, prev_balance),
        "chart_labels": [r["category__name"] for r in category_rows],
        "chart_values": [float(r["total"]) for r in category_rows],
        "trend_labels": trend_labels, "trend_income": trend_income, "trend_expenses": trend_expenses,
    }
    return render(request, "dashboard/home.html", context)
