"""Cliente HTTP concreto (httpx) que implementa NotificationClientInterface."""

import logging

import httpx

from app.clients.notification_client_interface import (
    NotificationClientInterface,
    NotificationDispatchResult,
)
from app.config import HTTP_TIMEOUT_SECONDS, NOTIFICATIONS_SERVICE_URL

logger = logging.getLogger(__name__)


class NotificationHttpClient(NotificationClientInterface):
    """Implementação concreta de comunicação síncrona HTTP/REST com o notifications-service.

    Aplica SRP (responsável apenas pelo transporte HTTP) e tolerância a falhas:
    captura erros de rede, timeout ou respostas inesperadas sem derrubar o users-service.
    """

    def __init__(
        self,
        base_url: str = NOTIFICATIONS_SERVICE_URL,
        timeout_seconds: float = HTTP_TIMEOUT_SECONDS,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout_seconds = timeout_seconds

    def send_welcome_notification(
        self,
        user_id: int,
        recipient: str,
        channel: str,
        subject: str,
        message: str,
    ) -> NotificationDispatchResult:
        """Executa POST /notifications no notifications-service com timeout e tratamento de falha."""
        endpoint = f"{self._base_url}/notifications"
        payload = {
            "user_id": user_id,
            "recipient": recipient,
            "channel": channel,
            "subject": subject,
            "message": message,
        }

        try:
            with httpx.Client(timeout=self._timeout_seconds) as client:
                response = client.post(endpoint, json=payload)
                response.raise_for_status()
                data = response.json()

            logger.info(
                "Notificação enviada com sucesso para user_id=%s (notification_id=%s, strategy=%s)",
                user_id,
                data.get("id"),
                data.get("strategy_used"),
            )
            return NotificationDispatchResult(
                delivered=True,
                notification_id=data.get("id"),
                strategy_used=data.get("strategy_used"),
            )

        except httpx.TimeoutException as exc:
            error_msg = (
                f"Tempo limite ({self._timeout_seconds}s) excedido ao contatar "
                f"notifications-service em {endpoint}."
            )
            logger.warning("%s Detalhe: %s", error_msg, exc)
            return NotificationDispatchResult(delivered=False, error_message=error_msg)

        except httpx.RequestError as exc:
            error_msg = (
                f"Falha de conexão com notifications-service em {endpoint}. "
                "O serviço pode estar fora do ar."
            )
            logger.warning("%s Detalhe: %s", error_msg, exc)
            return NotificationDispatchResult(delivered=False, error_message=error_msg)

        except httpx.HTTPStatusError as exc:
            error_msg = (
                f"notifications-service respondeu com erro HTTP {exc.response.status_code}: "
                f"{exc.response.text}"
            )
            logger.warning("%s", error_msg)
            return NotificationDispatchResult(delivered=False, error_message=error_msg)
