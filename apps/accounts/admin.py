from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.models import Group

from unfold.admin import ModelAdmin
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from apps.accounts.models import User, AuditLog

admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm

    list_display = ("username", "email", "get_full_name", "role", "is_active_employee", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active", "is_active_employee")
    search_fields = ("username", "email", "first_name", "last_name")
    ordering = ("-date_joined",)

    fieldsets = (
        (None, {"fields": ("username", "password")}),
        ("Personal Info", {"fields": ("first_name", "last_name", "email", "phone", "avatar")}),
        ("Role & Employment", {"fields": ("role", "department", "is_active_employee", "date_joined_company")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "email", "role", "password1", "password2", "is_staff", "is_active"),
        }),
    )

    @admin.display(description="Full name")
    def get_full_name(self, obj):
        return obj.get_full_name()

    def get_form(self, request, obj=None, **kwargs):
        """Use add_form (with password1/password2) on the 'Add user' page.

        Unfold's ModelAdmin.get_fieldsets() already swaps to add_fieldsets when
        obj is None, but it does not swap the form class itself - that has to be
        done here, the same way django.contrib.auth.admin.UserAdmin does it.
        """
        if obj is None:
            kwargs["form"] = self.add_form
        return super().get_form(request, obj, **kwargs)


@admin.register(Group)
class GroupAdmin(ModelAdmin, BaseGroupAdmin):
    pass


@admin.register(AuditLog)
class AuditLogAdmin(ModelAdmin):
    list_display = ("created_at", "user", "action", "model_name", "object_repr")
    list_filter = ("action", "model_name")
    search_fields = ("object_repr", "details", "user__username")
    date_hierarchy = "created_at"
    readonly_fields = [f.name for f in AuditLog._meta.fields]

    def has_add_permission(self, request):
        return False
