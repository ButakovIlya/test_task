from dataclasses import dataclass
from uuid import UUID

from payouts.domain.enums import PayoutStatus


@dataclass(frozen=True)
class CreatePayoutCommand:
    amount: str
    currency: str
    recipient_details: dict
    description: str | None = None
    idempotency_key: str | None = None


@dataclass(frozen=True)
class UpdatePayoutStatusCommand:
    payout_id: UUID
    status: PayoutStatus
