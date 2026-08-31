from django.contrib import admin, messages
from unfold.admin import ModelAdmin, TabularInline

from apps.purchases.models import PurchaseOrder, PurchaseOrderItem


class PurchaseOrderItemInline(TabularInline):
    model = PurchaseOrderItem
    extra = 1
    autocomplete_fields = ("product",)
    fields = ("product", "quantity", "unit_price", "tax_rate")


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(ModelAdmin):
    list_display = ("po_number", "supplier", "warehouse", "status", "order_date", "grand_total")
    list_filter = ("status", "warehouse", "supplier")
    search_fields = ("po_number", "supplier__name")
    readonly_fields = ("po_number", "subtotal", "tax_total", "grand_total")
    autocomplete_fields = ("supplier", "warehouse")
    inlines = [PurchaseOrderItemInline]
    actions = ["mark_as_received"]

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def save_formset(self, request, form, formset, change):
        super().save_formset(request, form, formset, change)
        form.instance.recalculate_totals()

    @admin.action(description="Mark selected POs as received (adds stock)")
    def mark_as_received(self, request, queryset):
        count = 0
        for po in queryset.exclude(status="received"):
            po.mark_received(user=request.user)
            count += 1
        self.message_user(request, f"{count} purchase order(s) marked as received.", level=messages.SUCCESS)
