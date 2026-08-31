from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from apps.reports import services


@login_required
def sales_chart_data(request):
    days = int(request.GET.get("days", 30))
    return JsonResponse(services.sales_last_n_days(days))


@login_required
def top_products_data(request):
    return JsonResponse(services.top_products(int(request.GET.get("limit", 5))))


@login_required
def expense_breakdown_data(request):
    return JsonResponse(services.expense_breakdown())


@login_required
def order_status_data(request):
    return JsonResponse(services.order_status_breakdown())
