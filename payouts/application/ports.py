from abc import ABC, abstractmethod
from typing import Any
from uuid import UUID

from payouts.domain.entities import Payout
from payouts.domain.enums import PayoutStatus


class PayoutRepository(ABC):
    @abstractmethod
    def create(
        self,
        *,
        amount: str,
        currency: str,
        recipient_details: dict[str, Any],
        description: str | None,
        idempotency_key: str | None,
    ) -> Payout:
        """Создать новую заявку."""
        raise NotImplementedError

    @abstractmethod
    def get(self, payout_id: UUID) -> Payout:
        """Получить заявку по ID."""
        raise NotImplementedError

    @abstractmethod
    def list(self) -> list[Payout]:
        """Получить список всех заявок."""
        raise NotImplementedError

    @abstractmethod
    def delete(self, payout_id: UUID) -> None:
        """Удалить заявку по ID."""
        raise NotImplementedError

    @abstractmethod
    def update_status(
        self, payout_id: UUID, new_status: PayoutStatus
    ) -> Payout:
        """Обновить статус заявки."""
        raise NotImplementedError

    @abstractmethod
    def find_by_idempotency_key(self, key: str) -> Payout | None:
        """Найти заявку по идемпотентному ключу."""
        raise NotImplementedError
