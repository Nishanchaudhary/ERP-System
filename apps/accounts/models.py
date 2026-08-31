import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class Role(models.TextChoices):
    ADMIN = "admin", _("Administrator")
    MANAGER = "manager", _("Manager")
    SALES = "sales", _("Sales Executive")
    PURCHASE = "purchase", _("Purchase Officer")
    ACCOUNTANT = "accountant", _("Accountant")
    INVENTORY = "inventory", _("Inventory Officer")
    HR = "hr", _("HR Officer")
    EMPLOYEE = "employee", _("Employee")


class User(AbstractUser):
    """Custom user model that drives Role Based Access Control (RBAC).

    Every user has a coarse `role` used for quick UI/permission checks plus
    standard Django Groups/Permissions for fine-grained control. A signal
    (see signals.py) keeps the user's Group membership in sync with `role`.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.EMPLOYEE)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    department = models.CharField(max_length=100, blank=True)
    is_active_employee = models.BooleanField(default=True)
    date_joined_company = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = _("User")
        verbose_name_plural = _("Users")
        ordering = ["-date_joined"]

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def is_admin_role(self):
        return self.role == Role.ADMIN or self.is_superuser


class AuditLog(models.Model):
    """Lightweight audit trail for sensitive actions across the ERP."""

    ACTION_CHOICES = [
        ("create", "Create"),
        ("update", "Update"),
        ("delete", "Delete"),
        ("login", "Login"),
        ("logout", "Logout"),
        ("export", "Export"),
        ("print", "Print/PDF"),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="audit_logs")
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=100, blank=True)
    object_repr = models.CharField(max_length=255, blank=True)
    details = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Audit Log")
        verbose_name_plural = _("Audit Logs")

    def __str__(self):
        return f"{self.user} - {self.action} - {self.model_name} ({self.created_at:%Y-%m-%d %H:%M})"
