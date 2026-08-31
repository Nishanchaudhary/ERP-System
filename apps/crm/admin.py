from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from apps.crm.models import Customer, CustomerInteraction


class InteractionInline(TabularInline):
    model = CustomerInteraction
    extra = 0
    fields = ("interaction_type", "subject", "details", "created_by", "created_at")
    readonly_fields = ("created_at",)


@admin.register(Customer)
class CustomerAdmin(ModelAdmin):
    list_display = ("name", "customer_type", "email", "phone", "status", "credit_limit", "assigned_to")
    list_filter = ("customer_type", "status")
    search_fields = ("name", "company_name", "email", "phone")
    autocomplete_fields = ("assigned_to",)
    inlines = [InteractionInline]


@admin.register(CustomerInteraction)
class CustomerInteractionAdmin(ModelAdmin):
    list_display = ("customer", "interaction_type", "subject", "created_by", "created_at")
    list_filter = ("interaction_type",)
    search_fields = ("subject", "details", "customer__name")
