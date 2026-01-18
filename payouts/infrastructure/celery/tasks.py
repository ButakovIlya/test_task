import logging
import time
from uuid import UUID

from celery import shared_task
from django.db import transaction

from payouts.domain.enums import PayoutStatus
from payouts.infrastructure.orm.models import PayoutRequest

logger = logging.getLogger(__name__)


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, max_retries=5)
def process_payout(self, payout_id: str) -> None:
    """
    Имитирует обработку выплаты.
    """

    pid = UUID(payout_id)
    with transaction.atomic():
        payout_request = PayoutRequest.objects.select_for_update().get(id=pid)

        if payout_request.status != PayoutStatus.NEW.value:
            logger.info("Skip processing payout=%s status=%s", payout_request.id, payout_request.status)
            return

        payout_request.status = PayoutStatus.PROCESSING.value
        payout_request.save(update_fields=["status", "updated_at"])

    logger.info("Processing payout=%s amount=%s %s", pid, payout_request.amount, payout_request.currency)
    time.sleep(1.0)

    with transaction.atomic():
        payout_request = PayoutRequest.objects.select_for_update().get(id=pid)

        if payout_request.status != PayoutStatus.PROCESSING.value:
            logger.info("Skip finalize payout=%s status=%s", payout_request.id, payout_request.status)
            return

        payout_request.status = PayoutStatus.APPROVED.value
        payout_request.save(update_fields=["status", "updated_at"])
        logger.info("Approved payout=%s", payout_request.id)
