from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
from django.db.models import Q

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="SavingsGoal", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("name", models.CharField(max_length=100)), ("target_amount", models.DecimalField(decimal_places=2, max_digits=12)),
            ("target_date", models.DateField(blank=True, null=True)), ("description", models.CharField(blank=True, max_length=240)),
            ("is_completed", models.BooleanField(default=False)), ("created_at", models.DateTimeField(auto_now_add=True)),
            ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="savings_goals", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering": ["is_completed", "target_date", "name"]}),
        migrations.AddConstraint(model_name="savingsgoal", constraint=models.CheckConstraint(condition=Q(target_amount__gt=0), name="goal_target_positive")),
        migrations.CreateModel(name="GoalContribution", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("amount", models.DecimalField(decimal_places=2, max_digits=12)), ("contribution_date", models.DateField()),
            ("note", models.CharField(blank=True, max_length=180)), ("created_at", models.DateTimeField(auto_now_add=True)),
            ("goal", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="contributions", to="goals.savingsgoal")),
            ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="goal_contributions", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering": ["-contribution_date", "-created_at"]}),
        migrations.AddConstraint(model_name="goalcontribution", constraint=models.CheckConstraint(condition=Q(amount__gt=0), name="goal_contribution_positive")),
    ]
