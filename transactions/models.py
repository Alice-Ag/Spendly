from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

class Category(models.Model):
    INCOME = "Income"
    EXPENSE = "Expense"
    TYPE_CHOICES = [(INCOME, "Income"), (EXPENSE, "Expense")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name="categories")
    name = models.CharField(max_length=100)
    category_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    color = models.CharField(max_length=7, blank=True, default="#64748b")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["category_type", "name"]
        constraints = [
            models.UniqueConstraint(fields=["user", "name", "category_type"],
                                    name="unique_category_name_per_user_type"),
        ]

    def __str__(self):
        return f"{self.name} ({self.category_type})"


class Transaction(models.Model):
    INCOME = "Income"
    EXPENSE = "Expense"
    TYPE_CHOICES = [(INCOME, "Income"), (EXPENSE, "Expense")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name="transactions")
    category = models.ForeignKey(Category, on_delete=models.PROTECT,
                                 related_name="transactions")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    transaction_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    PAYMENT_METHOD_CHOICES = [
        ("Cash", "Cash"), ("UPI", "UPI"), ("Debit Card", "Debit card"),
        ("Credit Card", "Credit card"), ("Bank Transfer", "Bank transfer"), ("Other", "Other"),
    ]
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default="Other")
    description = models.TextField(blank=True)
    transaction_date = models.DateField()
    recurring_rule = models.ForeignKey("RecurringTransaction", null=True, blank=True, on_delete=models.SET_NULL, related_name="generated_transactions")
    recurring_occurrence_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-transaction_date", "-created_at"]
        indexes = [
            models.Index(fields=["user", "transaction_date"]),
            models.Index(fields=["user", "transaction_type"]),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="transaction_amount_positive"),
            models.UniqueConstraint(fields=["recurring_rule", "recurring_occurrence_date"], condition=Q(recurring_rule__isnull=False), name="unique_recurring_occurrence"),
        ]

    def clean(self):
        errors = {}
        if self.category_id:
            if self.category.user_id != self.user_id:
                errors["category"] = "Choose a category belonging to your account."
            if self.category.category_type != self.transaction_type:
                errors["category"] = "Category type must match transaction type."
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.transaction_type}: {self.amount} on {self.transaction_date}"


class RecurringTransaction(models.Model):
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    FREQUENCY_CHOICES = [(WEEKLY, "Weekly"), (MONTHLY, "Monthly")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recurring_transactions")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="recurring_transactions")
    transaction_type = models.CharField(max_length=10, choices=Transaction.TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=180, blank=True)
    payment_method = models.CharField(max_length=20, choices=Transaction.PAYMENT_METHOD_CHOICES, default="Other")
    frequency = models.CharField(max_length=10, choices=FREQUENCY_CHOICES, default=MONTHLY)
    next_due = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["next_due", "id"]
        constraints = [models.CheckConstraint(condition=Q(amount__gt=0), name="recurring_amount_positive")]

    def clean(self):
        errors = {}
        if self.category_id and self.user_id:
            if self.category.user_id != self.user_id:
                errors["category"] = "Choose a category belonging to your account."
            elif self.category.category_type != self.transaction_type:
                errors["category"] = "Category type must match transaction type."
        if self.end_date and self.next_due and self.end_date < self.next_due:
            errors["end_date"] = "End date cannot be earlier than the next due date."
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.description or self.category.name} · {self.frequency}"
