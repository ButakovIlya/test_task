import uuid

from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="PayoutRequest",
            fields=[
                (
                    "id",
                    models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, serialize=False),
                ),
                ("amount", models.DecimalField(max_digits=18, decimal_places=2)),
                ("currency", models.CharField(max_length=3)),
                ("recipient_details", models.JSONField()),
                ("description", models.TextField(blank=True, null=True)),
                (
                    "status",
                    models.CharField(
                        max_length=16,
                        default="NEW",
                        choices=[
                            ("NEW", "NEW"),
                            ("PROCESSING", "PROCESSING"),
                            ("APPROVED", "APPROVED"),
                            ("REJECTED", "REJECTED"),
                            ("CANCELED", "CANCELED"),
                        ],
                        db_index=True,
                    ),
                ),
                ("idempotency_key", models.CharField(max_length=64, unique=True, null=True, blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "db_table": "payout_requests",
                "ordering": ["-created_at"],
            },
        ),
        migrations.AddIndex(
            model_name="payoutrequest",
            index=models.Index(fields=["status", "created_at"], name="payout_req_status_created_idx"),
        ),
    ]
