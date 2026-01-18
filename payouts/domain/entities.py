from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from .enums import PayoutStatus


@dataclass(frozen=True)
class Payout:
    id: UUID
    amount: str
    currency: str
    recipient_details: dict
    status: PayoutStatus
    description: str | None
    idempotency_key: str | None
    created_at: datetime
    updated_at: datetime
