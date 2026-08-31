"""Aggregation helpers that power both the Unfold dashboard and /reports/ JSON endpoints."""
from datetime import timedelta

from django.db.models import Sum, Count
from django.utils import timezone

from apps.sales.models import SalesOrder, Invoice
from apps.purchases.models import PurchaseOrder
from apps.accounting.models import Expense, Income
from apps.inventory.models import Product
from apps.crm.models import Customer


def kpi_summary():
    today = timezone.now().date()
    month_start = today.replace(day=1)

    total_sales = SalesOrder.objects.filter(status__in=["confirmed", "shipped", "completed"]).aggregate(
        t=Sum("grand_total"))["t"] or 0
    sales_this_month = SalesOrder.objects.filter(
        order_date__gte=month_start, status__in=["confirmed", "shipped", "completed"]
    ).aggregate(t=Sum("grand_total"))["t"] or 0
    total_expenses = Expense.objects.aggregate(t=Sum("amount"))["t"] or 0
    total_income = Income.objects.aggregate(t=Sum("amount"))["t"] or 0
    outstanding = Invoice.objects.exclude(status__in=["paid", "void"]).aggregate(
        t=Sum("sales_order__grand_total"))["t"] or 0
    paid_amt = Invoice.objects.exclude(status__in=["paid", "void"]).aggregate(t=Sum("amount_paid"))["t"] or 0
    outstanding = outstanding - paid_amt

    return {
        "total_sales": total_sales,
        "sales_this_month": sales_this_month,
        "total_expenses": total_expenses,
        "total_income": total_income,
        "net_profit": total_income + total_sales - total_expenses,
        "outstanding_invoices": outstanding,
        "total_customers": Customer.objects.count(),
        "total_products": Product.objects.count(),
        "low_stock_products": [p for p in Product.objects.all() if p.is_low_stock][:10],
        "open_purchase_orders": PurchaseOrder.objects.exclude(status__in=["received", "cancelled"]).count(),
        "pending_sales_orders": SalesOrder.objects.filter(status__in=["draft", "confirmed"]).count(),
    }


def sales_last_n_days(n=30):
    today = timezone.now().date()
    start = today - timedelta(days=n - 1)
    qs = (
        SalesOrder.objects.filter(order_date__gte=start)
        .values("order_date")
        .annotate(total=Sum("grand_total"), count=Count("id"))
        .order_by("order_date")
    )
    by_date = {row["order_date"]: row for row in qs}
    labels, totals, counts = [], [], []
    for i in range(n):
        d = start + timedelta(days=i)
        labels.append(d.strftime("%b %d"))
        row = by_date.get(d)
        totals.append(float(row["total"]) if row else 0)
        counts.append(row["count"] if row else 0)
    return {"labels": labels, "totals": totals, "counts": counts}


def top_products(limit=5):
    from apps.sales.models import SalesOrderItem
    qs = (
        SalesOrderItem.objects.values("product__name")
        .annotate(qty=Sum("quantity"))
        .order_by("-qty")[:limit]
    )
    return {"labels": [r["product__name"] for r in qs], "values": [r["qty"] for r in qs]}


def expense_breakdown():
    qs = (
        Expense.objects.values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )
    return {"labels": [r["category__name"] or "Uncategorized" for r in qs], "values": [float(r["total"]) for r in qs]}


def order_status_breakdown():
    qs = SalesOrder.objects.values("status").annotate(count=Count("id"))
    return {"labels": [r["status"] for r in qs], "values": [r["count"] for r in qs]}
