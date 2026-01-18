from django.contrib import admin

from payouts.infrastructure.orm.models import PayoutRequest


@admin.register(PayoutRequest)
class PayoutRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "status", "amount", "currency", "created_at", "updated_at")
    list_filter = ("status", "currency")
    search_fields = ("id", "idempotency_key")
