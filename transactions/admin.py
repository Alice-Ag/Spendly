from django.contrib import admin
from .models import Category, Transaction

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "category_type", "user", "created_at")
    list_filter = ("category_type",)

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("user", "transaction_type", "amount", "category", "transaction_date")
    list_filter = ("transaction_type", "transaction_date")
    search_fields = ("description", "user__username")

from .models import RecurringTransaction
admin.site.register(RecurringTransaction)
