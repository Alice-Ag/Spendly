from django import forms
from .models import SavingsGoal, GoalContribution

class SavingsGoalForm(forms.ModelForm):
    class Meta:
        model = SavingsGoal
        fields = ["name", "target_amount", "target_date", "description"]
        widgets = {"target_date": forms.DateInput(attrs={"type": "date"}), "description": forms.TextInput(attrs={"placeholder": "What are you saving for?"})}

class GoalContributionForm(forms.ModelForm):
    class Meta:
        model = GoalContribution
        fields = ["amount", "contribution_date", "note"]
        widgets = {"contribution_date": forms.DateInput(attrs={"type": "date"}), "note": forms.TextInput(attrs={"placeholder": "Optional note"})}
