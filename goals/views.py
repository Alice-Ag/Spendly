from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.utils import timezone
from .forms import SavingsGoalForm, GoalContributionForm
from .models import SavingsGoal, GoalContribution

@login_required
def goal_list(request):
    form = SavingsGoalForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        goal = form.save(commit=False)
        goal.user = request.user
        goal.save()
        messages.success(request, "Savings goal created.")
        return redirect("goal_list")
    goals = SavingsGoal.objects.filter(user=request.user).prefetch_related("contributions")
    return render(request, "goals/list.html", {"form": form, "goals": goals})

@login_required
@require_POST
def goal_contribute(request, pk):
    goal = get_object_or_404(SavingsGoal, pk=pk, user=request.user)
    form = GoalContributionForm(request.POST)
    if form.is_valid():
        contribution = form.save(commit=False)
        contribution.goal = goal
        contribution.user = request.user
        contribution.save()
        if goal.contributed >= goal.target_amount:
            goal.is_completed = True
            goal.save(update_fields=["is_completed"])
            messages.success(request, "Congratulations! You reached your savings goal.")
        else:
            messages.success(request, "Savings contribution recorded.")
    else:
        messages.error(request, "Please enter a valid contribution amount and date.")
    return redirect("goal_list")

@login_required
@require_POST
def goal_delete(request, pk):
    goal = get_object_or_404(SavingsGoal, pk=pk, user=request.user)
    goal.delete()
    messages.success(request, "Savings goal deleted.")
    return redirect("goal_list")
