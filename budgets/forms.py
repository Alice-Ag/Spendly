
from django import forms
from transactions.models import Category
from .models import Budget


class BudgetForm(forms.ModelForm):

    class Meta:
        model = Budget

        fields = [
            "category",
            "amount",
            "month",
            "year"
        ]

        widgets = {
            "month": forms.NumberInput(
                attrs={"min": 1, "max": 12}
            ),
            "year": forms.NumberInput(
                attrs={"min": 2000, "max": 2100}
            ),
        }

    def __init__(self, *args, user=None, **kwargs):

        super().__init__(*args, **kwargs)

        self.user = user

        if user is not None:

            # Assign logged-in user before validation
            self.instance.user = user

            # Only show this user's expense categories
            self.fields["category"].queryset = (
                Category.objects.filter(
                    user=user,
                    category_type=Category.EXPENSE
                )
            )

    def save(self, commit=True):

        obj = super().save(commit=False)

        obj.user = self.user

        if commit:
            obj.save()

        return obj
