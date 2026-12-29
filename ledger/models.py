from django.db import models


class Workspace(models.Model):
    slug = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=160)
    base_currency = models.CharField(max_length=3, default="USD")

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.slug


class Customer(models.Model):
    workspace = models.ForeignKey(
        Workspace, on_delete=models.CASCADE, related_name="customers"
    )
    name = models.CharField(max_length=160)
    email = models.EmailField(max_length=254)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name


class Invoice(models.Model):
    STATUS_OPEN = "open"
    STATUS_PAID = "paid"
    STATUS_VOID = "void"
    STATUS_CHOICES = [
        (STATUS_OPEN, "Open"),
        (STATUS_PAID, "Paid"),
        (STATUS_VOID, "Void"),
    ]

    workspace = models.ForeignKey(
        Workspace, on_delete=models.CASCADE, related_name="invoices"
    )
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name="invoices"
    )
    number = models.CharField(max_length=48)
    status = models.CharField(max_length=8, choices=STATUS_CHOICES)
    total_cents = models.BigIntegerField()
    issued_on = models.DateField()
    due_on = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        indexes = [
            models.Index(
                fields=["workspace", "-due_on", "-id"],
                name="alt_inv_ws_due_id",
            ),
            models.Index(
                fields=["workspace", "status", "-due_on", "-id"],
                name="alt_inv_ws_status_due_id",
            ),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["workspace", "number"],
                name="uniq_invoice_number_per_workspace",
            ),
            models.CheckConstraint(
                condition=models.Q(total_cents__gte=0),
                name="invoice_total_nonnegative",
            ),
        ]

    def __str__(self):
        return self.number


class Payment(models.Model):
    invoice = models.ForeignKey(
        Invoice, on_delete=models.CASCADE, related_name="payments"
    )
    amount_cents = models.BigIntegerField()
    paid_at = models.DateTimeField()

    class Meta:
        ordering = ["id"]
        indexes = [
            models.Index(
                fields=["invoice", "-paid_at"],
                name="alt_pay_inv_paid",
            )
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount_cents__gt=0),
                name="payment_amount_positive",
            )
        ]


class Refund(models.Model):
    invoice = models.ForeignKey(
        Invoice, on_delete=models.CASCADE, related_name="refunds"
    )
    amount_cents = models.BigIntegerField()
    refunded_at = models.DateTimeField()

    class Meta:
        ordering = ["id"]
        indexes = [
            models.Index(
                fields=["invoice", "-refunded_at"],
                name="alt_ref_inv_refunded",
            )
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount_cents__gt=0),
                name="refund_amount_positive",
            )
        ]
