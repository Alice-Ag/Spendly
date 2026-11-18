from django.db import migrations, models
import django.db.models.deletion
from django.db.models import Q

class Migration(migrations.Migration):
    dependencies = [("transactions", "0001_initial")]
    operations = [
        migrations.CreateModel(name="RecurringTransaction", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("transaction_type", models.CharField(choices=[("Income", "Income"), ("Expense", "Expense")], max_length=10)),
            ("amount", models.DecimalField(decimal_places=2, max_digits=12)),
            ("description", models.CharField(blank=True, max_length=180)),
            ("payment_method", models.CharField(choices=[("Cash", "Cash"), ("UPI", "UPI"), ("Debit Card", "Debit card"), ("Credit Card", "Credit card"), ("Bank Transfer", "Bank transfer"), ("Other", "Other")], default="Other", max_length=20)),
            ("frequency", models.CharField(choices=[("weekly", "Weekly"), ("monthly", "Monthly")], default="monthly", max_length=10)),
            ("next_due", models.DateField()), ("end_date", models.DateField(blank=True, null=True)),
            ("is_active", models.BooleanField(default=True)), ("created_at", models.DateTimeField(auto_now_add=True)),
            ("category", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="recurring_transactions", to="transactions.category")),
            ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="recurring_transactions", to="auth.user")),
        ], options={"ordering": ["next_due", "id"]}),
        migrations.AddConstraint(model_name="recurringtransaction", constraint=models.CheckConstraint(condition=Q(amount__gt=0), name="recurring_amount_positive")),
        migrations.AddField(model_name="transaction", name="payment_method", field=models.CharField(choices=[("Cash", "Cash"), ("UPI", "UPI"), ("Debit Card", "Debit card"), ("Credit Card", "Credit card"), ("Bank Transfer", "Bank transfer"), ("Other", "Other")], default="Other", max_length=20)),
        migrations.AddField(model_name="transaction", name="recurring_occurrence_date", field=models.DateField(blank=True, null=True)),
        migrations.AddField(model_name="transaction", name="recurring_rule", field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="generated_transactions", to="transactions.recurringtransaction")),
        migrations.AddConstraint(model_name="transaction", constraint=models.UniqueConstraint(condition=Q(recurring_rule__isnull=False), fields=("recurring_rule", "recurring_occurrence_date"), name="unique_recurring_occurrence")),
    ]
