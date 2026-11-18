from datetime import date
from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import SavingsGoal, GoalContribution

class SavingsGoalTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="goaluser", password="TestPass123!")
        self.client.login(username="goaluser", password="TestPass123!")
        self.goal = SavingsGoal.objects.create(user=self.user, name="Laptop", target_amount=Decimal("50000"))

    def test_user_can_add_contribution(self):
        response = self.client.post(reverse("goal_contribute", args=[self.goal.pk]), {"amount":"5000", "contribution_date":"2026-11-15", "note":"Monthly saving"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.goal.contributions.count(), 1)

    def test_goal_data_is_user_scoped(self):
        other = User.objects.create_user(username="othergoal", password="TestPass123!")
        self.client.logout(); self.client.login(username="othergoal", password="TestPass123!")
        response = self.client.post(reverse("goal_contribute", args=[self.goal.pk]), {"amount":"100", "contribution_date":"2026-11-15"})
        self.assertEqual(response.status_code, 404)
