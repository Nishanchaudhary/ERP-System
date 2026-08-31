from django.contrib import admin
from unfold.admin import ModelAdmin

from apps.accounting.models import (
    Account, ExpenseCategory, Expense, IncomeCategory, Income, Transaction,
)


@admin.register(Account)
class AccountAdmin(ModelAdmin):
    list_display = ("name", "account_type", "opening_balance", "current_balance_display", "is_active")
    list_filter = ("account_type", "is_active")
    search_fields = ("name",)

    @admin.display(description="Current Balance")
    def current_balance_display(self, obj):
        return obj.current_balance


@admin.register(ExpenseCategory)
class ExpenseCategoryAdmin(ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Expense)
class ExpenseAdmin(ModelAdmin):
    list_display = ("title", "category", "amount", "payment_method", "date", "recorded_by")
    list_filter = ("category", "payment_method")
    search_fields = ("title", "note")
    date_hierarchy = "date"
    autocomplete_fields = ("account",)

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.recorded_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(IncomeCategory)
class IncomeCategoryAdmin(ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Income)
class IncomeAdmin(ModelAdmin):
    list_display = ("title", "category", "amount", "date", "recorded_by")
    list_filter = ("category",)
    search_fields = ("title", "note")
    date_hierarchy = "date"
    autocomplete_fields = ("account",)

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.recorded_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Transaction)
class TransactionAdmin(ModelAdmin):
    list_display = ("date", "account", "entry_type", "amount", "description", "reference")
    list_filter = ("entry_type", "account")
    search_fields = ("description", "reference")
    date_hierarchy = "date"
    autocomplete_fields = ("account",)
