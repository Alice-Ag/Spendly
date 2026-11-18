from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from transactions.models import Category

class Budget(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name="budgets")
    category = models.ForeignKey(Category, on_delete=models.PROTECT,
                                 related_name="budgets")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    month = models.PositiveSmallIntegerField()
    year = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-year", "-month", "category__name"]
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="budget_amount_positive"),
            models.CheckConstraint(condition=Q(month__gte=1) & Q(month__lte=12),
                                   name="budget_month_between_1_and_12"),
            models.UniqueConstraint(fields=["user", "category", "month", "year"],
                                    name="unique_user_category_month_budget"),
        ]

    def clean(self):
        errors = {}
        if self.category_id:
            if self.category.user_id != self.user_id:
                errors["category"] = "Choose a category belonging to your account."
            if self.category.category_type != Category.EXPENSE:
                errors["category"] = "Budgets can only be created for expense categories."
        if self.month and not 1 <= self.month <= 12:
            errors["month"] = "Month must be between 1 and 12."
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.category.name} – {self.month}/{self.year}"
