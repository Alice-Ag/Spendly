from datetime import date
from calendar import month_name
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from transactions.models import Transaction
from .forms import BudgetForm
from .models import Budget

@login_required
def budget_list(request):
    today = date.today()
    try:
        month = int(request.GET.get("month", today.month))
        year = int(request.GET.get("year", today.year))
        if not 1 <= month <= 12 or not 2000 <= year <= 2100:
            raise ValueError
    except (TypeError, ValueError):
        month, year = today.month, today.year

    form = BudgetForm(request.POST or None, user=request.user, initial={"month": month, "year": year})
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Budget saved.")
        return redirect(f"{request.path}?month={form.cleaned_data['month']}&year={form.cleaned_data['year']}")

    budgets = Budget.objects.filter(user=request.user, month=month, year=year).select_related("category")
    items = []
    for budget in budgets:
        spent = Transaction.objects.filter(user=request.user, category=budget.category,
            transaction_type="Expense", transaction_date__year=budget.year,
            transaction_date__month=budget.month).aggregate(total=Sum("amount"))["total"] or Decimal("0")
        percent = float(spent / budget.amount * 100) if budget.amount else 0
        items.append({"budget": budget, "spent": spent, "remaining": budget.amount-spent, "percent": percent,
                      "status": "exceeded" if percent >= 100 else "warning" if percent >= 80 else "healthy"})
    historical = Budget.objects.filter(user=request.user).values("year","month").distinct().order_by("-year","-month")[:18]
    return render(request, "budgets/list.html", {"form": form, "items": items, "month": month, "year": year, "historical": historical, "month_options": [(i, month_name[i]) for i in range(1, 13)]})

@login_required
@require_POST
def budget_delete(request, pk):
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    budget.delete()
    messages.success(request, "Budget deleted.")
    return redirect(f"/budgets/?month={budget.month}&year={budget.year}")
