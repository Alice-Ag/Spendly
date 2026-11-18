from datetime import date, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from transactions.models import Category, Transaction
from budgets.models import Budget

class Command(BaseCommand):
    help = "Create a demo user, categories, transactions and budgets."

    def handle(self, *args, **options):
        user, created = User.objects.get_or_create(username="demo", defaults={"email": "demo@example.com"})
        if created:
            user.set_password("SpendlyDemo123!")
            user.save()
        if Transaction.objects.filter(user=user).exists():
            self.stdout.write(self.style.WARNING("Demo transactions already exist; skipping seed."))
            return

        categories = {}
        for name, kind, color in [
            ("Salary", "Income", "#16a34a"),
            ("Freelancing", "Income", "#0d9488"),
            ("Food", "Expense", "#f59e0b"),
            ("Shopping", "Expense", "#8b5cf6"),
            ("Transport", "Expense", "#3b82f6"),
            ("Bills", "Expense", "#ef4444"),
        ]:
            categories[name], _ = Category.objects.get_or_create(
                user=user, name=name, category_type=kind, defaults={"color": color}
            )

        today = date.today()
        sample = [
            ("Income", "Salary", "Monthly salary", Decimal("45000.00"), 2),
            ("Income", "Freelancing", "Design project", Decimal("5000.00"), 5),
            ("Expense", "Food", "Groceries", Decimal("1200.00"), 3),
            ("Expense", "Food", "Lunch", Decimal("450.00"), 4),
            ("Expense", "Shopping", "Clothing", Decimal("2200.00"), 7),
            ("Expense", "Transport", "Cab and metro", Decimal("850.00"), 9),
            ("Expense", "Bills", "Internet bill", Decimal("999.00"), 11),
        ]
        for kind, cat, desc, amount, days_ago in sample:
            Transaction.objects.create(
                user=user, category=categories[cat], transaction_type=kind,
                description=desc, amount=amount,
                transaction_date=today - timedelta(days=days_ago)
            )
        Budget.objects.get_or_create(
            user=user, category=categories["Food"], month=today.month, year=today.year,
            defaults={"amount": Decimal("5000.00")}
        )
        Budget.objects.get_or_create(
            user=user, category=categories["Shopping"], month=today.month, year=today.year,
            defaults={"amount": Decimal("4000.00")}
        )
        self.stdout.write(self.style.SUCCESS(
            "Demo data created. Login: demo / SpendlyDemo123!"
        ))
