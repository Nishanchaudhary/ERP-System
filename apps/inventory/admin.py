from django.contrib import admin
from unfold.admin import ModelAdmin

from apps.inventory.models import Category, Warehouse, Product, StockLevel, StockMovement


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ("name", "parent")
    search_fields = ("name",)


@admin.register(Warehouse)
class WarehouseAdmin(ModelAdmin):
    list_display = ("name", "location", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "location")


class StockLevelInline(admin.TabularInline):
    model = StockLevel
    extra = 0
    readonly_fields = ("warehouse", "quantity")
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Product)
class ProductAdmin(ModelAdmin):
    list_display = ("sku", "name", "category", "unit", "cost_price", "selling_price",
                     "total_stock_display", "is_low_stock_display", "is_active")
    list_filter = ("category", "unit", "is_active", "supplier")
    search_fields = ("sku", "name", "barcode")
    autocomplete_fields = ("supplier",)
    inlines = [StockLevelInline]

    @admin.display(description="Stock")
    def total_stock_display(self, obj):
        return obj.total_stock

    @admin.display(description="Low stock", boolean=True)
    def is_low_stock_display(self, obj):
        return obj.is_low_stock


@admin.register(StockMovement)
class StockMovementAdmin(ModelAdmin):
    list_display = ("created_at", "product", "warehouse", "movement_type", "reason", "quantity", "reference", "created_by")
    list_filter = ("movement_type", "reason", "warehouse")
    search_fields = ("product__name", "product__sku", "reference")
    date_hierarchy = "created_at"
    autocomplete_fields = ("product",)

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
