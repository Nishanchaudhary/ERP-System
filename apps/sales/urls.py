from django.urls import path

from apps.sales import views

app_name = "sales"

urlpatterns = [
    path("invoice/<int:pk>/pdf/", views.invoice_pdf_view, name="invoice_pdf"),
]
