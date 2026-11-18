from django.urls import path
from . import views
urlpatterns = [
    path("", views.report_center, name="report_center"),
    path("csv/", views.export_csv, name="export_csv"),
    path("pdf/", views.export_pdf, name="export_pdf"),
]
