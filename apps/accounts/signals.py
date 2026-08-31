from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.accounts.models import User


ROLE_GROUP_MAP = {
    "admin": "Administrators",
    "manager": "Managers",
    "sales": "Sales Team",
    "purchase": "Purchase Team",
    "accountant": "Accountants",
    "inventory": "Inventory Team",
    "hr": "HR Team",
    "employee": "Employees",
}


@receiver(post_save, sender=User)
def sync_role_group(sender, instance, created, **kwargs):
    """Keep the user's Django Group in sync with their `role` field so
    RBAC works both via role-based checks and standard Group permissions."""
    group_name = ROLE_GROUP_MAP.get(instance.role)
    if not group_name:
        return
    group, _ = Group.objects.get_or_create(name=group_name)
    instance.groups.add(group)
