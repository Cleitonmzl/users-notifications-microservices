"""Contrato abstrato (Strategy Pattern) para estratégias de envio de notificações."""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.models.notification import NotificationStatus


@dataclass(frozen=True)
class DeliveryResult:
    """Resultado padronizado retornado por qualquer estratégia de envio."""

    status: NotificationStatus
    strategy_used: str
    delivery_details: str


class NotificationStrategy(ABC):
    """Interface base do padrão Strategy (também reforça SRP e OCP)."""

    @abstractmethod
    def send(self, recipient: str, subject: str, message: str) -> DeliveryResult:
        """Executa o envio da notificação pelo canal específico da estratégia."""
