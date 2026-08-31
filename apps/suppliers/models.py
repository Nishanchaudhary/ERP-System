from django.db import models


class Supplier(models.Model):
    STATUS_CHOICES = [("active", "Active"), ("inactive", "Inactive"), ("blacklisted", "Blacklisted")]

    name = models.CharField(max_length=255)
    company_name = models.CharField(max_length=255, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    tax_id = models.CharField(max_length=50, blank=True)
    payment_terms = models.CharField(max_length=100, blank=True, help_text="e.g. Net 30")
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default="active")
    rating = models.PositiveSmallIntegerField(default=5, help_text="1-5 supplier rating")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
