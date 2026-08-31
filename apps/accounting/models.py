from django.db import models


class Account(models.Model):
    """Simple chart of accounts for basic bookkeeping."""
    TYPE_CHOICES = [
        ("asset", "Asset"), ("liability", "Liability"),
        ("equity", "Equity"), ("income", "Income"), ("expense", "Expense"),
    ]
    name = models.CharField(max_length=150, unique=True)
    account_type = models.CharField(max_length=15, choices=TYPE_CHOICES)
    opening_balance = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.get_account_type_display()})"

    @property
    def current_balance(self):
        credits = self.transactions.filter(entry_type="credit").aggregate(t=models.Sum("amount"))["t"] or 0
        debits = self.transactions.filter(entry_type="debit").aggregate(t=models.Sum("amount"))["t"] or 0
        if self.account_type in ("asset", "expense"):
            return self.opening_balance + debits - credits
        return self.opening_balance + credits - debits


class ExpenseCategory(models.Model):
    name = models.CharField(max_length=150, unique=True)

    class Meta:
        verbose_name_plural = "Expense Categories"

    def __str__(self):
        return self.name


class Expense(models.Model):
    PAYMENT_METHOD = [("cash", "Cash"), ("bank", "Bank Transfer"), ("card", "Card"), ("other", "Other")]

    category = models.ForeignKey(ExpenseCategory, on_delete=models.SET_NULL, null=True, related_name="expenses")
    account = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True, related_name="expenses")
    title = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHOD, default="cash")
    date = models.DateField()
    receipt = models.FileField(upload_to="receipts/expenses/", blank=True, null=True)
    note = models.TextField(blank=True)
    recorded_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.title} - {self.amount}"


class IncomeCategory(models.Model):
    name = models.CharField(max_length=150, unique=True)

    class Meta:
        verbose_name_plural = "Income Categories"

    def __str__(self):
        return self.name


class Income(models.Model):
    category = models.ForeignKey(IncomeCategory, on_delete=models.SET_NULL, null=True, related_name="incomes")
    account = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True, related_name="incomes")
    title = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    note = models.TextField(blank=True)
    recorded_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.title} - {self.amount}"


class Transaction(models.Model):
    """Double-entry-lite ledger transaction against an Account."""
    ENTRY_TYPES = [("debit", "Debit"), ("credit", "Credit")]

    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="transactions")
    entry_type = models.CharField(max_length=10, choices=ENTRY_TYPES)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    description = models.CharField(max_length=255, blank=True)
    reference = models.CharField(max_length=100, blank=True)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.account} - {self.entry_type} - {self.amount}"
