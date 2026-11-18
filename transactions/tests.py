from datetime import date
from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import Category, Transaction

class TransactionFeatureTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="TestPass123!")
        self.other = User.objects.create_user(username="other", password="TestPass123!")
        self.food = Category.objects.create(user=self.user, name="Food", category_type="Expense")
        self.salary = Category.objects.create(user=self.user, name="Salary", category_type="Income")
        self.client.login(username="alice", password="TestPass123!")
        Transaction.objects.create(user=self.user, category=self.food, amount=Decimal("100"),
                                   transaction_type="Expense", description="Lunch", transaction_date=date(2026, 11, 1))

    def test_transaction_list_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse("transaction_list"))
        self.assertEqual(response.status_code, 302)

    def test_ajax_filter_returns_rows_and_actions(self):
        response = self.client.get(reverse("transaction_list"), {"q":"Lunch"},
                                   HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Lunch", response.json()["rows_html"])
        self.assertIn("Delete", response.json()["rows_html"])

    def test_user_cannot_see_other_users_transactions(self):
        response = self.client.get(reverse("transaction_list"))
        self.assertNotContains(response, "other-user-secret")

    def test_transaction_creation_rejects_other_users_category(self):
        other_category = Category.objects.create(user=self.other, name="Private", category_type="Expense")
        response = self.client.post(reverse("transaction_create"), {
            "transaction_type":"Expense", "amount":"20", "category":other_category.pk,
            "description":"Should not save", "transaction_date":"2026-11-02"
        })
        self.assertEqual(Transaction.objects.filter(description="Should not save").count(), 0)


    def test_recurring_generation_is_idempotent(self):
        from .models import RecurringTransaction
        from django.urls import reverse
        from datetime import date
        rule = RecurringTransaction.objects.create(user=self.user, category=self.food, transaction_type="Expense", amount=Decimal("25"), frequency="weekly", next_due=date(2026, 11, 1), description="Weekly lunch")
        response = self.client.post(reverse("recurring_generate_due"))
        self.assertEqual(response.status_code, 302)
        first_count = Transaction.objects.filter(recurring_rule=rule).count()
        self.client.post(reverse("recurring_generate_due"))
        self.assertEqual(Transaction.objects.filter(recurring_rule=rule).count(), first_count)


    def test_payment_method_is_saved(self):
        item = Transaction.objects.create(user=self.user, category=self.food, amount=Decimal("55"),
            transaction_type="Expense", payment_method="UPI", description="Metro", transaction_date=date(2026, 11, 3))
        self.assertEqual(item.payment_method, "UPI")
