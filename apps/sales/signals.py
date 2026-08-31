"""Email notifications for key sales events (order confirmed, invoice paid)."""
from django.core.mail import EmailMessage
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.sales.models import SalesOrder


def _send(subject, body, to):
    if not to:
        return
    EmailMessage(subject, body, settings.DEFAULT_FROM_EMAIL, [to]).send(fail_silently=True)


@receiver(post_save, sender=SalesOrder)
def notify_order_status(sender, instance, created, **kwargs):
    if created:
        _send(
            f"Order {instance.order_number} received",
            f"Hi {instance.customer.name},\n\nWe've received your order "
            f"{instance.order_number} totaling {instance.grand_total}.\n\nThank you!",
            instance.customer.email,
        )
    elif instance.status == "shipped":
        _send(
            f"Order {instance.order_number} shipped",
            f"Hi {instance.customer.name},\n\nYour order {instance.order_number} has shipped.",
            instance.customer.email,
        )

