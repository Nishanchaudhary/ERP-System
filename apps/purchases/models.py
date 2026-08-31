from decimal import Decimal

from django.db import models

from apps.suppliers.models import Supplier
from apps.inventory.models import Product, Warehouse


class PurchaseOrder(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"), ("ordered", "Ordered"), ("received", "Received"),
        ("cancelled", "Cancelled"),
    ]

    po_number = models.CharField(max_length=30, unique=True, editable=False)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name="purchase_orders")
    warehouse = models.ForeignKey(Warehouse, on_delete=models.SET_NULL, null=True, related_name="purchase_orders")
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default="draft")
    order_date = models.DateField(auto_now_add=True)
    expected_date = models.DateField(null=True, blank=True)
    received_date = models.DateField(null=True, blank=True)

    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=0, editable=False)
    tax_total = models.DecimalField(max_digits=14, decimal_places=2, default=0, editable=False)
    grand_total = models.DecimalField(max_digits=14, decimal_places=2, default=0, editable=False)

    notes = models.TextField(blank=True)
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.po_number

    def save(self, *args, **kwargs):
        if not self.po_number:
            last = PurchaseOrder.objects.order_by("id").last()
            next_id = (last.id + 1) if last else 1
            self.po_number = f"PO-{next_id:06d}"
        super().save(*args, **kwargs)

    def recalculate_totals(self):
        items = self.items.all()
        self.subtotal = sum((i.line_total for i in items), Decimal("0"))
        self.tax_total = sum((i.tax_amount for i in items), Decimal("0"))
        self.grand_total = self.subtotal + self.tax_total
        self.save(update_fields=["subtotal", "tax_total", "grand_total"])

    def mark_received(self, user=None):
        """Receive stock into warehouse and update movement ledger."""
        from apps.inventory.models import StockMovement
        for item in self.items.all():
            StockMovement.objects.create(
                product=item.product, warehouse=self.warehouse, movement_type="in",
                reason="purchase", quantity=item.quantity, reference=self.po_number,
                created_by=user,
            )
        self.status = "received"
        from django.utils import timezone
        self.received_date = timezone.now().date()
        self.save(update_fields=["status", "received_date"])


class PurchaseOrderItem(models.Model):
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    @property
    def line_total(self):
        return self.quantity * self.unit_price

    @property
    def tax_amount(self):
        return (self.line_total * self.tax_rate) / 100

    @property
    def line_total_with_tax(self):
        return self.line_total + self.tax_amount

    def __str__(self):
        return f"{self.product} x {self.quantity}"
