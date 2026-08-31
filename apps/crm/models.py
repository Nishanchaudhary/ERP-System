from django.db import models


class Customer(models.Model):
    TYPE_CHOICES = [("individual", "Individual"), ("business", "Business")]
    STATUS_CHOICES = [("lead", "Lead"), ("active", "Active"), ("inactive", "Inactive")]

    name = models.CharField(max_length=255)
    customer_type = models.CharField(max_length=15, choices=TYPE_CHOICES, default="individual")
    company_name = models.CharField(max_length=255, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    tax_id = models.CharField(max_length=50, blank=True)
    credit_limit = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default="lead")
    assigned_to = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name="customers")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def total_purchased(self):
        agg = self.sales_orders.filter(status="completed").aggregate(total=models.Sum("grand_total"))
        return agg["total"] or 0


class CustomerInteraction(models.Model):
    INTERACTION_TYPES = [("call", "Call"), ("email", "Email"), ("meeting", "Meeting"), ("note", "Note")]

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="interactions")
    interaction_type = models.CharField(max_length=15, choices=INTERACTION_TYPES)
    subject = models.CharField(max_length=255)
    details = models.TextField(blank=True)
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.customer} - {self.subject}"
