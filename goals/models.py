from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Sum

class SavingsGoal(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="savings_goals")
    name = models.CharField(max_length=100)
    target_amount = models.DecimalField(max_digits=12, decimal_places=2)
    target_date = models.DateField(null=True, blank=True)
    description = models.CharField(max_length=240, blank=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["is_completed", "target_date", "name"]
        constraints = [models.CheckConstraint(condition=models.Q(target_amount__gt=0), name="goal_target_positive")]

    @property
    def contributed(self):
        return self.contributions.aggregate(total=Sum("amount"))["total"] or Decimal("0")

    @property
    def progress(self):
        return min(100, float(self.contributed / self.target_amount * 100)) if self.target_amount else 0

    @property
    def remaining(self):
        return max(Decimal("0"), self.target_amount - self.contributed)

    def clean(self):
        if self.target_amount is not None and self.target_amount <= 0:
            raise ValidationError({"target_amount": "Target amount must be greater than zero."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class GoalContribution(models.Model):
    goal = models.ForeignKey(SavingsGoal, on_delete=models.CASCADE, related_name="contributions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="goal_contributions")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    contribution_date = models.DateField()
    note = models.CharField(max_length=180, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-contribution_date", "-created_at"]
        constraints = [models.CheckConstraint(condition=models.Q(amount__gt=0), name="goal_contribution_positive")]

    def clean(self):
        if self.goal_id and self.user_id and self.goal.user_id != self.user_id:
            raise ValidationError({"goal": "This savings goal does not belong to your account."})
        if self.amount is not None and self.amount <= 0:
            raise ValidationError({"amount": "Contribution must be greater than zero."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
