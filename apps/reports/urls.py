from django.urls import path

from apps.reports import views

app_name = "reports"

urlpatterns = [
    path("sales-chart/", views.sales_chart_data, name="sales_chart"),
    path("top-products/", views.top_products_data, name="top_products"),
    path("expense-breakdown/", views.expense_breakdown_data, name="expense_breakdown"),
    path("order-status/", views.order_status_data, name="order_status"),
]
