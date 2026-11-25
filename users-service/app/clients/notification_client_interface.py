"""Abstração de comunicação com o notifications-service (Princípio SOLID — DIP).

O UserService (módulo de alto nível) depende exclusivamente desta interface,
nunca da implementação concreta de transporte HTTP (NotificationHttpClient).
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class NotificationDispatchResult:
    """Resultado padronizado de uma tentativa de envio ao notifications-service."""

    delivered: bool
    notification_id: int | None = None
    strategy_used: str | None = None
    error_message: str | None = None


class NotificationClientInterface(ABC):
    """Contrato abstrato para disparo de notificações de boas-vindas (DIP)."""

    @abstractmethod
    def send_welcome_notification(
        self,
        user_id: int,
        recipient: str,
        channel: str,
        subject: str,
        message: str,
    ) -> NotificationDispatchResult:
        """Envia uma notificação ao microsserviço externo sem acoplar o domínio ao HTTP."""
