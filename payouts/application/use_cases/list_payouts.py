from payouts.application.ports import PayoutRepository
from payouts.application.use_cases.base import UseCase


class ListPayoutsUseCase(UseCase):
    def __init__(self, repo: PayoutRepository) -> None:
        self._repo = repo

    def execute(self):
        return self._repo.list()
