from django.contrib import admin, messages
from django.urls import reverse
from django.utils.html import format_html

from unfold.admin import ModelAdmin, TabularInline

from apps.sales.models import SalesOrder, SalesOrderItem, Invoice, Payment


class SalesOrderItemInline(TabularInline):
    model = SalesOrderItem
    extra = 1
    autocomplete_fields = ("product",)
    fields = ("product", "quantity", "unit_price", "tax_rate")


@admin.register(SalesOrder)
class SalesOrderAdmin(ModelAdmin):
    list_display = ("order_number", "customer", "status", "payment_status", "order_date", "grand_total", "invoice_link")
    list_filter = ("status", "payment_status", "warehouse")
    search_fields = ("order_number", "customer__name")
    readonly_fields = ("order_number", "subtotal", "tax_total", "grand_total")
    autocomplete_fields = ("customer", "warehouse")
    inlines = [SalesOrderItemInline]
    actions = ["mark_as_shipped", "generate_invoices"]

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.sales_rep = request.user
        super().save_model(request, obj, form, change)

    def save_formset(self, request, form, formset, change):
        super().save_formset(request, form, formset, change)
        form.instance.recalculate_totals()

    @admin.display(description="Invoice")
    def invoice_link(self, obj):
        if hasattr(obj, "invoice"):
            url = reverse("admin:sales_invoice_change", args=[obj.invoice.pk])
            return format_html('<a href="{}">{}</a>', url, obj.invoice.invoice_number)
        return "-"

    @admin.action(description="Mark selected orders as shipped (deducts stock)")
    def mark_as_shipped(self, request, queryset):
        count = 0
        for order in queryset.exclude(status__in=["shipped", "completed", "cancelled"]):
            order.fulfill(user=request.user)
            count += 1
        self.message_user(request, f"{count} order(s) marked as shipped.", level=messages.SUCCESS)

    @admin.action(description="Generate invoices for selected orders")
    def generate_invoices(self, request, queryset):
        count = 0
        for order in queryset:
            if not hasattr(order, "invoice"):
                Invoice.objects.create(sales_order=order)
                count += 1
        self.message_user(request, f"{count} invoice(s) generated.", level=messages.SUCCESS)


class PaymentInline(TabularInline):
    model = Payment
    extra = 0
    fields = ("amount", "method", "date", "reference", "received_by")


@admin.register(Invoice)
class InvoiceAdmin(ModelAdmin):
    list_display = ("invoice_number", "sales_order", "issue_date", "due_date", "amount_paid",
                     "balance_due_display", "status", "download_pdf")
    list_filter = ("status",)
    search_fields = ("invoice_number", "sales_order__order_number", "sales_order__customer__name")
    readonly_fields = ("invoice_number", "amount_paid", "status")
    autocomplete_fields = ("sales_order",)
    inlines = [PaymentInline]

    @admin.display(description="Balance Due")
    def balance_due_display(self, obj):
        return obj.balance_due

    @admin.display(description="PDF")
    def download_pdf(self, obj):
        url = reverse("sales:invoice_pdf", args=[obj.pk])
        return format_html(
            '<a class="button" href="{}?view=1" target="_blank">View</a>&nbsp;'
            '<a class="button" href="{}">Download</a>', url, url
        )


@admin.register(Payment)
class PaymentAdmin(ModelAdmin):
    list_display = ("invoice", "amount", "method", "date", "reference", "received_by")
    list_filter = ("method",)
    search_fields = ("invoice__invoice_number", "reference")
    autocomplete_fields = ("invoice",)

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.received_by = request.user
        super().save_model(request, obj, form, change)
