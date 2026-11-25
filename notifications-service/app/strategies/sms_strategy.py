"""Estratégia concreta de envio de notificações por SMS."""

import logging

from app.models.notification import NotificationStatus
from app.strategies.base import DeliveryResult, NotificationStrategy

logger = logging.getLogger(__name__)


class SmsNotificationStrategy(NotificationStrategy):
    """Responsável exclusivamente pelo despacho de notificações via SMS (SRP)."""

    def send(self, recipient: str, subject: str, message: str) -> DeliveryResult:
        details = f"[SMS] Mensagem SMS enviada via gateway para {recipient} (Assunto: {subject})"
        logger.info("%s | Mensagem: %s", details, message)
        return DeliveryResult(
            status=NotificationStatus.ENVIADA,
            strategy_used=self.__class__.__name__,
            delivery_details=details,
        )
