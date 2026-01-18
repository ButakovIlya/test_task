from rest_framework import serializers

from payouts.domain.enums import PayoutStatus
from payouts.infrastructure.orm.models import PayoutRequest


class PayoutCreateSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=18, decimal_places=2)
    currency = serializers.ChoiceField(
        choices=PayoutRequest.Currency.choices
    )
    recipient_details = serializers.JSONField()
    description = serializers.CharField(required=False, allow_blank=True, allow_null=True)


class PayoutStatusPatchSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[s.value for s in PayoutStatus])


class PayoutReadSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    amount = serializers.CharField()
    currency = serializers.CharField()
    recipient_details = serializers.JSONField()
    status = serializers.CharField()
    description = serializers.CharField(allow_null=True)
    idempotency_key = serializers.CharField(allow_null=True)
    created_at = serializers.DateTimeField()
    updated_at = serializers.DateTimeField()
