from uuid import UUID

from payouts.application.ports import PayoutRepository
from payouts.application.use_cases.base import UseCase


class DeletePayoutUseCase(UseCase):
    def __init__(self, repo: PayoutRepository) -> None:
        self._repo = repo

    def execute(self, payout_id: UUID) -> None:
        self._repo.delete(payout_id)
