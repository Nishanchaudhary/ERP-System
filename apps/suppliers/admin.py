from django.contrib import admin
from unfold.admin import ModelAdmin

from apps.suppliers.models import Supplier


@admin.register(Supplier)
class SupplierAdmin(ModelAdmin):
    list_display = ("name", "company_name", "email", "phone", "status", "rating", "payment_terms")
    list_filter = ("status", "rating", "country")
    search_fields = ("name", "company_name", "email", "phone", "tax_id")
