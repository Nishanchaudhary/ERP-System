from decimal import Decimal

from django.db import models

from apps.crm.models import Customer
from apps.inventory.models import Product, Warehouse


class SalesOrder(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"), ("confirmed", "Confirmed"), ("shipped", "Shipped"),
        ("completed", "Completed"), ("cancelled", "Cancelled"),
    ]
    PAYMENT_STATUS = [("unpaid", "Unpaid"), ("partial", "Partially Paid"), ("paid", "Paid")]

    order_number = models.CharField(max_length=30, unique=True, editable=False)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="sales_orders")
    warehouse = models.ForeignKey(Warehouse, on_delete=models.SET_NULL, null=True, related_name="sales_orders")
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default="draft")
    payment_status = models.CharField(max_length=10, choices=PAYMENT_STATUS, default="unpaid")
    order_date = models.DateField(auto_now_add=True)
    delivery_date = models.DateField(null=True, blank=True)

    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=0, editable=False)
    tax_total = models.DecimalField(max_digits=14, decimal_places=2, default=0, editable=False)
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    grand_total = models.DecimalField(max_digits=14, decimal_places=2, default=0, editable=False)

    notes = models.TextField(blank=True)
    sales_rep = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="sales_orders")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.order_number

    def save(self, *args, **kwargs):
        if not self.order_number:
            last = SalesOrder.objects.order_by("id").last()
            next_id = (last.id + 1) if last else 1
            self.order_number = f"SO-{next_id:06d}"
        super().save(*args, **kwargs)

    def recalculate_totals(self):
        items = self.items.all()
        self.subtotal = sum((i.line_total for i in items), Decimal("0"))
        self.tax_total = sum((i.tax_amount for i in items), Decimal("0"))
        self.grand_total = self.subtotal + self.tax_total - self.discount
        self.save(update_fields=["subtotal", "tax_total", "grand_total"])

    def fulfill(self, user=None):
        """Deduct stock for each line item when the order ships."""
        from apps.inventory.models import StockMovement
        for item in self.items.all():
            StockMovement.objects.create(
                product=item.product, warehouse=self.warehouse, movement_type="out",
                reason="sale", quantity=item.quantity, reference=self.order_number,
                created_by=user,
            )
        self.status = "shipped"
        self.save(update_fields=["status"])


class SalesOrderItem(models.Model):
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name="items")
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


class Invoice(models.Model):
    STATUS_CHOICES = [("unpaid", "Unpaid"), ("partial", "Partially Paid"), ("paid", "Paid"), ("void", "Void")]

    invoice_number = models.CharField(max_length=30, unique=True, editable=False)
    sales_order = models.OneToOneField(SalesOrder, on_delete=models.CASCADE, related_name="invoice")
    issue_date = models.DateField(auto_now_add=True)
    due_date = models.DateField(null=True, blank=True)
    amount_paid = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="unpaid")
    pdf_file = models.FileField(upload_to="invoices/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.invoice_number

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            last = Invoice.objects.order_by("id").last()
            next_id = (last.id + 1) if last else 1
            self.invoice_number = f"INV-{next_id:06d}"
        super().save(*args, **kwargs)

    @property
    def balance_due(self):
        return self.sales_order.grand_total - self.amount_paid


class Payment(models.Model):
    METHOD_CHOICES = [("cash", "Cash"), ("bank", "Bank Transfer"), ("card", "Card"), ("cheque", "Cheque")]

    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    method = models.CharField(max_length=10, choices=METHOD_CHOICES, default="cash")
    date = models.DateField()
    reference = models.CharField(max_length=100, blank=True)
    received_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.invoice} - {self.amount}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        inv = self.invoice
        total_paid = inv.payments.aggregate(t=models.Sum("amount"))["t"] or 0
        inv.amount_paid = total_paid
        if total_paid <= 0:
            inv.status = "unpaid"
        elif total_paid < inv.sales_order.grand_total:
            inv.status = "partial"
        else:
            inv.status = "paid"
        inv.save(update_fields=["amount_paid", "status"])
        inv.sales_order.payment_status = inv.status if inv.status != "void" else "unpaid"
        inv.sales_order.save(update_fields=["payment_status"])

        from django.core.mail import EmailMessage
        from django.conf import settings
        customer_email = inv.sales_order.customer.email
        if customer_email:
            EmailMessage(
                f"Payment received for {inv.invoice_number}",
                f"We received a payment of {self.amount} for invoice {inv.invoice_number}. "
                f"Remaining balance: {inv.balance_due}.",
                settings.DEFAULT_FROM_EMAIL,
                [customer_email],
            ).send(fail_silently=True)
