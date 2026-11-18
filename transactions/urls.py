from django.urls import path
from . import views

urlpatterns = [
    path("", views.transaction_list, name="transaction_list"),
    path("add/", views.transaction_create, name="transaction_create"),
    path("<int:pk>/edit/", views.transaction_edit, name="transaction_edit"),
    path("<int:pk>/delete/", views.transaction_delete, name="transaction_delete"),
    path("recurring/", views.recurring_list, name="recurring_list"),
    path("recurring/generate/", views.recurring_generate_due, name="recurring_generate_due"),
    path("recurring/<int:pk>/toggle/", views.recurring_toggle, name="recurring_toggle"),
    path("categories/", views.category_list, name="category_list"),
    path("categories/<int:pk>/delete/", views.category_delete, name="category_delete"),
]
