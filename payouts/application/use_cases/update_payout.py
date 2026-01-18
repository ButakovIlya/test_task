from payouts.application.dtos import UpdatePayoutStatusCommand
from payouts.application.ports import PayoutRepository
from payouts.application.use_cases.base import UseCase


class UpdatePayoutStatusUseCase(UseCase):
    def __init__(self, repo: PayoutRepository) -> None:
        self._repo = repo

    def execute(self, cmd: UpdatePayoutStatusCommand):
        return self._repo.update_status(cmd.payout_id, cmd.status)
