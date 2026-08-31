from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.suppliers.models import Supplier


class Category(models.Model):
    name = models.CharField(max_length=150, unique=True)
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.CASCADE, related_name="children")
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Warehouse(models.Model):
    name = models.CharField(max_length=150, unique=True)
    location = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    UNIT_CHOICES = [
        ("pcs", "Pieces"), ("kg", "Kilogram"), ("g", "Gram"), ("l", "Litre"),
        ("box", "Box"), ("m", "Meter"), ("hr", "Hour"), ("set", "Set"),
    ]

    sku = models.CharField(max_length=50, unique=True)
    barcode = models.CharField(max_length=100, blank=True)
    name = models.CharField(max_length=255)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name="products")
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name="products")
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, default="pcs")
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="products/", blank=True, null=True)

    cost_price = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    selling_price = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Tax % applied on sale")

    reorder_level = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.sku})"

    @property
    def total_stock(self):
        agg = self.stock_levels.aggregate(total=models.Sum("quantity"))
        return agg["total"] or 0

    @property
    def is_low_stock(self):
        return self.total_stock <= self.reorder_level

    @property
    def profit_margin(self):
        if self.cost_price:
            return round(((self.selling_price - self.cost_price) / self.cost_price) * 100, 2)
        return 0


class StockLevel(models.Model):
    """Current quantity of a Product held in a specific Warehouse."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="stock_levels")
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name="stock_levels")
    quantity = models.IntegerField(default=0)

    class Meta:
        unique_together = ("product", "warehouse")

    def __str__(self):
        return f"{self.product} @ {self.warehouse}: {self.quantity}"


class StockMovement(models.Model):
    MOVEMENT_TYPES = [
        ("in", "Stock In"), ("out", "Stock Out"),
        ("adjustment", "Adjustment"), ("transfer", "Transfer"),
    ]
    REASON_CHOICES = [
        ("purchase", "Purchase"), ("sale", "Sale"), ("return", "Return"),
        ("damage", "Damage/Loss"), ("manual", "Manual Adjustment"), ("transfer", "Warehouse Transfer"),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="movements")
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name="movements")
    movement_type = models.CharField(max_length=15, choices=MOVEMENT_TYPES)
    reason = models.CharField(max_length=20, choices=REASON_CHOICES, default="manual")
    quantity = models.PositiveIntegerField()
    reference = models.CharField(max_length=100, blank=True, help_text="PO/SO number etc.")
    note = models.TextField(blank=True)
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_movement_type_display()} - {self.product} ({self.quantity})"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            self._apply_to_stock()

    def _apply_to_stock(self):
        level, _ = StockLevel.objects.get_or_create(product=self.product, warehouse=self.warehouse)
        if self.movement_type == "in":
            level.quantity += self.quantity
        elif self.movement_type == "out":
            level.quantity -= self.quantity
        elif self.movement_type == "adjustment":
            level.quantity = self.quantity
        level.save()
