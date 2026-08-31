"""Unfold DASHBOARD_CALLBACK - computes KPIs/chart data for the admin homepage."""
import json

from apps.reports import services


def dashboard_callback(request, context):
    kpis = services.kpi_summary()
    sales_series = services.sales_last_n_days(30)
    top_prods = services.top_products(6)
    expense_bd = services.expense_breakdown()
    order_status = services.order_status_breakdown()

    context.update({
        "kpis": kpis,
        "sales_chart_json": json.dumps(sales_series),
        "top_products_json": json.dumps(top_prods),
        "expense_breakdown_json": json.dumps(expense_bd),
        "order_status_json": json.dumps(order_status),
    })
    return context
