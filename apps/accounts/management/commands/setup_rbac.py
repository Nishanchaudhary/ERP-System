from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand

# Maps each role/group to the app_labels of models it should fully manage.
ROLE_APP_PERMISSIONS = {
    "Administrators": None,  # full access, handled separately (superuser-like)
    "Managers": ["crm", "suppliers", "inventory", "sales", "purchases",
                 "accounting", "hr", "reports", "dashboard"],
    "Sales Team": ["crm", "sales", "inventory"],
    "Purchase Team": ["suppliers", "purchases", "inventory"],
    "Accountants": ["accounting", "sales", "purchases", "reports"],
    "Inventory Team": ["inventory", "purchases"],
    "HR Team": ["hr"],
    "Employees": [],
}


class Command(BaseCommand):
    help = "Creates default RBAC groups and assigns model permissions per role."

    def handle(self, *args, **options):
        for group_name, app_labels in ROLE_APP_PERMISSIONS.items():
            group, created = Group.objects.get_or_create(name=group_name)
            if app_labels is None:
                perms = Permission.objects.all()
            elif not app_labels:
                perms = Permission.objects.none()
            else:
                perms = Permission.objects.filter(content_type__app_label__in=app_labels)
            group.permissions.set(perms)
            status = "created" if created else "updated"
            self.stdout.write(self.style.SUCCESS(
                f"Group '{group_name}' {status} with {perms.count()} permissions."
            ))
        self.stdout.write(self.style.SUCCESS("RBAC setup complete."))
