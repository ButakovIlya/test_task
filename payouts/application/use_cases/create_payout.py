from django.db import transaction

from payouts.application.dtos import CreatePayoutCommand
from payouts.application.ports import PayoutRepository
from payouts.application.use_cases.base import UseCase
from payouts.domain.errors import IdempotencyConflictError, ValidationError
from payouts.domain.value_objects import Money
from payouts.infrastructure.celery.tasks import process_payout


class CreatePayoutUseCase(UseCase):
    def __init__(self, repo: PayoutRepository) -> None:
        self._repo = repo

    def execute(self, cmd: CreatePayoutCommand):
        money = Money.create(cmd.amount, cmd.currency)

        if not isinstance(cmd.recipient_details, dict) or not cmd.recipient_details:
            raise ValidationError("recipient_details must be a non-empty object")

        if cmd.idempotency_key:
            existing = self._repo.find_by_idempotency_key(cmd.idempotency_key)
            if existing:
                if existing.amount != str(money.amount) or existing.currency != money.currency:
                    raise IdempotencyConflictError("key already used with different payload")
                return existing

        with transaction.atomic():
            payout = self._repo.create(
                amount=str(money.amount),
                currency=money.currency,
                recipient_details=cmd.recipient_details,
                description=cmd.description,
                idempotency_key=cmd.idempotency_key,
            )

            transaction.on_commit(lambda: process_payout.delay(str(payout.id)))

        return payout
