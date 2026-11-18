from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.utils.dateparse import parse_date
from django.db.models import Sum
from django.db import transaction as db_transaction
from datetime import timedelta
from django.utils import timezone
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import TransactionForm, CategoryForm, RecurringTransactionForm
from .models import Transaction, Category, RecurringTransaction

SORTS = {
    "date": "transaction_date", "-date": "-transaction_date",
    "amount": "amount", "-amount": "-amount",
    "category": "category__name", "-category": "-category__name",
}

def filtered_transactions(request):
    qs = Transaction.objects.filter(user=request.user).select_related("category")
    q = request.GET.get("q", "").strip()
    kind = request.GET.get("type", "")
    category_id = request.GET.get("category", "")
    start = request.GET.get("start", "")
    end = request.GET.get("end", "")
    payment_method = request.GET.get("payment_method", "")
    if q:
        qs = qs.filter(description__icontains=q)
    if kind in ("Income", "Expense"):
        qs = qs.filter(transaction_type=kind)
    if payment_method in {choice[0] for choice in Transaction.PAYMENT_METHOD_CHOICES}:
        qs = qs.filter(payment_method=payment_method)
    if category_id.isdigit():
        qs = qs.filter(category_id=int(category_id), category__user=request.user)
    start_date = parse_date(start) if start else None
    end_date = parse_date(end) if end else None
    if start_date:
        qs = qs.filter(transaction_date__gte=start_date)
    if end_date:
        qs = qs.filter(transaction_date__lte=end_date)
    sort = request.GET.get("sort", "-date")
    qs = qs.order_by(SORTS.get(sort, "-transaction_date"), "-created_at")
    return qs

@login_required
def transaction_list(request):
    qs = filtered_transactions(request)
    totals = qs.aggregate(total=Sum("amount"))
    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get("page"))
    context = {
        "page_obj": page_obj, "transactions": page_obj.object_list,
        "categories": Category.objects.filter(user=request.user),
        "payment_methods": Transaction.PAYMENT_METHOD_CHOICES,
        "total_count": paginator.count, "filtered_total": totals["total"] or 0,
        "current_sort": request.GET.get("sort", "-date"),
        "filters": {k: request.GET.get(k, "") for k in ("q","type","category","start","end","payment_method")},
    }
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        return JsonResponse({
            "rows_html": render_to_string("transactions/_rows.html", context, request=request),
            "pagination_html": render_to_string("transactions/_pagination.html", context, request=request),
            "count": paginator.count,
            "total": str(context["filtered_total"]),
        })
    return render(request, "transactions/list.html", context)

@login_required
def transaction_create(request):
    form = TransactionForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Transaction saved.")
        return redirect("transaction_list")
    return render(request, "transactions/form.html", {"form": form, "heading": "Add transaction"})

@login_required
def transaction_edit(request, pk):
    obj = get_object_or_404(Transaction, pk=pk, user=request.user)
    form = TransactionForm(request.POST or None, instance=obj, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Transaction updated.")
        return redirect("transaction_list")
    return render(request, "transactions/form.html", {"form": form, "heading": "Edit transaction"})

@login_required
@require_POST
def transaction_delete(request, pk):
    obj = get_object_or_404(Transaction, pk=pk, user=request.user)
    obj.delete()
    messages.success(request, "Transaction deleted.")
    return redirect("transaction_list")

@login_required
def category_list(request):
    categories = Category.objects.filter(user=request.user)
    form = CategoryForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Category created.")
        return redirect("category_list")
    return render(request, "transactions/categories.html", {"categories": categories, "form": form})

@login_required
@require_POST
def category_delete(request, pk):
    obj = get_object_or_404(Category, pk=pk, user=request.user)
    try:
        obj.delete()
        messages.success(request, "Category deleted.")
    except Exception:
        messages.error(request, "This category is in use and cannot be deleted.")
    return redirect("category_list")


@login_required
def recurring_list(request):
    form = RecurringTransactionForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Recurring transaction schedule created.")
        return redirect("recurring_list")
    schedules = RecurringTransaction.objects.filter(user=request.user).select_related("category")
    return render(request, "transactions/recurring.html", {"form": form, "schedules": schedules})

@login_required
@require_POST
def recurring_generate_due(request):
    today = timezone.localdate()
    created = 0
    with db_transaction.atomic():
        schedules = RecurringTransaction.objects.select_for_update().filter(user=request.user, is_active=True, next_due__lte=today).select_related("category")
        for schedule in schedules:
            while schedule.next_due <= today and (not schedule.end_date or schedule.next_due <= schedule.end_date):
                occurrence = schedule.next_due
                Transaction.objects.get_or_create(
                    recurring_rule=schedule, recurring_occurrence_date=occurrence,
                    defaults={"user": request.user, "category": schedule.category,
                              "amount": schedule.amount, "transaction_type": schedule.transaction_type,
                              "payment_method": schedule.payment_method,
                              "description": schedule.description or f"Recurring: {schedule.category.name}",
                              "transaction_date": occurrence})
                created += 1
                if schedule.frequency == RecurringTransaction.WEEKLY:
                    schedule.next_due += timedelta(days=7)
                else:
                    from calendar import monthrange
                    from datetime import date
                    month = schedule.next_due.month + 1
                    year = schedule.next_due.year + (1 if month == 13 else 0)
                    month = 1 if month == 13 else month
                    day = min(schedule.next_due.day, monthrange(year, month)[1])
                    schedule.next_due = date(year, month, day)
            if schedule.end_date and schedule.next_due > schedule.end_date:
                schedule.is_active = False
            schedule.save(update_fields=["next_due", "is_active"])
    messages.success(request, f"Generated {created} due transaction(s)." if created else "No recurring transactions were due today.")
    return redirect("recurring_list")

@login_required
@require_POST
def recurring_toggle(request, pk):
    schedule = get_object_or_404(RecurringTransaction, pk=pk, user=request.user)
    schedule.is_active = not schedule.is_active
    schedule.save(update_fields=["is_active"])
    messages.success(request, "Recurring schedule updated.")
    return redirect("recurring_list")
