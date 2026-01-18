import uuid

from django.db import models


class PayoutRequest(models.Model):
    class Status(models.TextChoices):
        NEW = "NEW"
        PROCESSING = "PROCESSING"
        APPROVED = "APPROVED"
        REJECTED = "REJECTED"
        CANCELED = "CANCELED"

    class Currency(models.TextChoices):
        EUR = "EUR", "Euro"
        USD = "USD", "US Dollar"
        GBP = "GBP", "British Pound"
        RUB = "RUB", "Russian Ruble"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    amount = models.DecimalField(max_digits=18, decimal_places=2)
    currency = models.CharField(
        max_length=3,
        choices=Currency.choices,
        db_index=True,
    )

    recipient_details = models.JSONField()
    description = models.TextField(blank=True, null=True)

    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.NEW,
        db_index=True,
    )

    idempotency_key = models.CharField(max_length=64, unique=True, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "payout_requests"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"], name="payout_req_status_created_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.id} {self.status} {self.amount} {self.currency}"
