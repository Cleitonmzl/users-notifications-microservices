"""Estratégia concreta de envio de notificações por Push."""

import logging

from app.models.notification import NotificationStatus
from app.strategies.base import DeliveryResult, NotificationStrategy

logger = logging.getLogger(__name__)


class PushNotificationStrategy(NotificationStrategy):
    """Responsável exclusivamente pelo despacho de notificações via Push (SRP)."""

    def send(self, recipient: str, subject: str, message: str) -> DeliveryResult:
        details = f"[PUSH] Notificação Push entregue ao dispositivo de {recipient} (Título: {subject})"
        logger.info("%s | Mensagem: %s", details, message)
        return DeliveryResult(
            status=NotificationStatus.ENVIADA,
            strategy_used=self.__class__.__name__,
            delivery_details=details,
        )
