from .enums import PayoutStatus
from .errors import StatusTransitionError

_ALLOWED = {
    PayoutStatus.NEW: {PayoutStatus.PROCESSING, PayoutStatus.CANCELED},
    PayoutStatus.PROCESSING: {PayoutStatus.APPROVED, PayoutStatus.REJECTED},
    PayoutStatus.APPROVED: {PayoutStatus.REJECTED, PayoutStatus.CANCELED},
    PayoutStatus.REJECTED: {PayoutStatus.CANCELED},
    PayoutStatus.CANCELED: set(),
}


def ensure_status_transition(old: PayoutStatus, new: PayoutStatus) -> None:
    if old == new:
        return
    allowed = _ALLOWED.get(old, set())
    if new not in allowed:
        raise StatusTransitionError(f"Transition {old} -> {new} is not allowed")
