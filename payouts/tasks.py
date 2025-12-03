import time
import logging

from celery import shared_task
from django.db import transaction

from .models import Payout, PayoutStatus

logger = logging.getLogger(__name__)


@shared_task
def process_payout(payout_id: str) -> None:
    try:
        payout = Payout.objects.get(id=payout_id)
    except Payout.DoesNotExist:
        logger.warning("Payout %s not found", payout_id)
        return

    if payout.status != PayoutStatus.PENDING:
        logger.info("Payout %s is not pending, skipping", payout_id)
        return

    # ставим статус processing
    with transaction.atomic():
        payout.status = PayoutStatus.PROCESSING
        payout.save(update_fields=["status", "updated_at"])

    # имитируем обработку (типа внешняя платёжка)
    time.sleep(2)

    with transaction.atomic():
        payout.status = PayoutStatus.SUCCESS
        payout.save(update_fields=["status", "updated_at"])

    logger.info("Payout %s processed successfully", payout_id)
