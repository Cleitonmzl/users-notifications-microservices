"""Estratégia concreta de envio de notificações por E-mail."""

import logging

from app.models.notification import NotificationStatus
from app.strategies.base import DeliveryResult, NotificationStrategy

logger = logging.getLogger(__name__)


class EmailNotificationStrategy(NotificationStrategy):
    """Responsável exclusivamente pelo despacho de notificações via E-mail (SRP)."""

    def send(self, recipient: str, subject: str, message: str) -> DeliveryResult:
        details = f"[EMAIL] E-mail despachado com sucesso para {recipient} (Assunto: {subject})"
        logger.info("%s | Mensagem: %s", details, message)
        return DeliveryResult(
            status=NotificationStatus.ENVIADA,
            strategy_used=self.__class__.__name__,
            delivery_details=details,
        )
