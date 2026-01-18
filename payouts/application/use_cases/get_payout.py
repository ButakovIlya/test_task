from uuid import UUID

from payouts.application.ports import PayoutRepository
from payouts.application.use_cases.base import UseCase


class GetPayoutUseCase(UseCase):
    def __init__(self, repo: PayoutRepository) -> None:
        self._repo = repo

    def execute(self, payout_id: UUID):
        return self._repo.get(payout_id)
