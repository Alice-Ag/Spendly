from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from transactions.models import Category
from .models import Budget

class BudgetFeatureTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="budgetuser", password="TestPass123!")
        self.category = Category.objects.create(user=self.user, name="Food", category_type="Expense")
        self.client.login(username="budgetuser", password="TestPass123!")

    def test_budget_page_loads(self):
        response = self.client.get(reverse("budget_list"))
        self.assertEqual(response.status_code, 200)

    def test_budget_saved_for_authenticated_user(self):
        response = self.client.post(reverse("budget_list"), {
            "category": self.category.pk, "amount": "5000", "month": 11, "year": 2026
        })
        self.assertEqual(Budget.objects.filter(user=self.user).count(), 1)
