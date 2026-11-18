
from django import forms
from .models import Category, Transaction, RecurringTransaction


# ==========================================
# TRANSACTION FORM
# ==========================================

class TransactionForm(forms.ModelForm):

    class Meta:
        model = Transaction

        fields = [
            "transaction_type",
            "amount",
            "category",
            "payment_method",
            "description",
            "transaction_date"
        ]

        widgets = {
            "transaction_date": forms.DateInput(
                attrs={"type": "date"}
            ),
            "description": forms.Textarea(attrs={"rows": 2, "placeholder": "Add a note (optional)"}),
        }

    def __init__(self, *args, user=None, **kwargs):

        super().__init__(*args, **kwargs)

        self.user = user

        if user is not None:

            # Assign logged-in user before validation
            self.instance.user = user

            # Display only this user's categories
            self.fields["category"].queryset = (
                Category.objects.filter(user=user)
            )

        self.fields["category"].empty_label = "Select category"

    def clean(self):

        cleaned = super().clean()

        category = cleaned.get("category")
        transaction_type = cleaned.get("transaction_type")

        if category and self.user:

            if category.user_id != self.user.id:

                self.add_error(
                    "category",
                    "Invalid category."
                )

            elif category.category_type != transaction_type:

                self.add_error(
                    "category",
                    "Select a category matching the transaction type."
                )

        return cleaned

    def save(self, commit=True):

        obj = super().save(commit=False)

        obj.user = self.user

        if commit:
            obj.save()

        return obj


# ==========================================
# CATEGORY FORM
# ==========================================

class CategoryForm(forms.ModelForm):

    class Meta:
        model = Category

        fields = [
            "name",
            "category_type",
            "color"
        ]

        widgets = {
            "color": forms.TextInput(
                attrs={"type": "color"}
            )
        }

    def __init__(self, *args, user=None, **kwargs):

        super().__init__(*args, **kwargs)

        self.user = user

    def save(self, commit=True):

        obj = super().save(commit=False)

        obj.user = self.user

        if commit:
            obj.save()

        return obj


class RecurringTransactionForm(forms.ModelForm):
    class Meta:
        model = RecurringTransaction
        fields = ["transaction_type", "amount", "category", "description", "payment_method", "frequency", "next_due", "end_date"]
        widgets = {
            "next_due": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.TextInput(attrs={"placeholder": "e.g. Monthly rent"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.fields["category"].queryset = Category.objects.filter(user=user) if user else Category.objects.none()

    def save(self, commit=True):
        obj = super().save(commit=False)
        obj.user = self.user
        if commit:
            obj.save()
        return obj
