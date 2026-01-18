from uuid import UUID

from django.db import transaction
from django.db.models import QuerySet

from payouts.application.ports import PayoutRepository
from payouts.domain.entities import Payout
from payouts.domain.enums import PayoutStatus
from payouts.domain.errors import NotFoundError, ValidationError
from payouts.domain.services import ensure_status_transition
from payouts.infrastructure.orm.models import PayoutRequest


def _to_domain(obj: PayoutRequest) -> Payout:
    return Payout(
        id=obj.id,
        amount=str(obj.amount),
        currency=obj.currency,
        recipient_details=obj.recipient_details,
        status=PayoutStatus(obj.status),
        description=obj.description,
        idempotency_key=obj.idempotency_key,
        created_at=obj.created_at,
        updated_at=obj.updated_at,
    )


class DjangoPayoutRepository(PayoutRepository):
    def _qs(self) -> QuerySet[PayoutRequest]:
        return PayoutRequest.objects.all()

    def create(
        self,
        *,
        amount: str,
        currency: str,
        recipient_details: dict,
        description: str | None,
        idempotency_key: str | None,
    ) -> Payout:
        obj = PayoutRequest.objects.create(
            amount=amount,
            currency=currency,
            recipient_details=recipient_details,
            description=description,
            idempotency_key=idempotency_key,
        )
        return _to_domain(obj)

    def get(self, payout_id: UUID) -> Payout:
        try:
            obj = self._qs().get(id=payout_id)
        except PayoutRequest.DoesNotExist as e:
            raise NotFoundError("Payout not found") from e
        return _to_domain(obj)

    def list(self) -> list[Payout]:
        return [_to_domain(x) for x in self._qs()]

    def delete(self, payout_id: UUID) -> None:
        deleted, _ = self._qs().filter(id=payout_id).delete()
        if deleted == 0:
            raise NotFoundError("Payout not found")

    def update_status(self, payout_id: UUID, new_status: PayoutStatus) -> Payout:
        with transaction.atomic():
            try:
                obj = self._qs().select_for_update().get(id=payout_id)
            except PayoutRequest.DoesNotExist as e:
                raise NotFoundError("Payout not found") from e

            old = PayoutStatus(obj.status)
            ensure_status_transition(old, new_status)

            obj.status = new_status.value
            obj.save(update_fields=["status", "updated_at"])
            obj.refresh_from_db()
            return _to_domain(obj)

    def find_by_idempotency_key(self, key: str) -> Payout | None:
        if not key:
            raise ValidationError("Empty idempotency key")
        obj = self._qs().filter(idempotency_key=key).first()
        return _to_domain(obj) if obj else None
