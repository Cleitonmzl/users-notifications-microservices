"""Contexto/Resolvedor dinâmico do padrão Strategy sem blocos if/else acoplados."""

from app.models.notification import NotificationChannel
from app.strategies.base import DeliveryResult, NotificationStrategy
from app.strategies.email_strategy import EmailNotificationStrategy
from app.strategies.push_strategy import PushNotificationStrategy
from app.strategies.sms_strategy import SmsNotificationStrategy


class UnsupportedChannelError(ValueError):
    """Exceção lançada quando não há estratégia registrada para o canal solicitado."""


class NotificationStrategyContext:
    """Seleciona e executa dinamicamente a estratégia correspondente ao canal.

    Demonstra o padrão Strategy e o princípio OCP (Open/Closed Principle):
    novos canais podem ser registrados via `register_strategy` sem modificar
    o método `execute` nem introduzir condicionais `if/elif/else`.
    """

    def __init__(
        self,
        strategies: dict[NotificationChannel, NotificationStrategy] | None = None,
    ) -> None:
        self._strategies: dict[NotificationChannel, NotificationStrategy] = (
            dict(strategies)
            if strategies is not None
            else {
                NotificationChannel.EMAIL: EmailNotificationStrategy(),
                NotificationChannel.SMS: SmsNotificationStrategy(),
                NotificationChannel.PUSH: PushNotificationStrategy(),
            }
        )

    def register_strategy(
        self,
        channel: NotificationChannel,
        strategy: NotificationStrategy,
    ) -> None:
        """Permite registrar ou substituir uma estratégia em tempo de execução (OCP)."""
        self._strategies[channel] = strategy

    def resolve(self, channel: NotificationChannel) -> NotificationStrategy:
        """Resolve a estratégia a partir do mapa de registros."""
        strategy = self._strategies.get(channel)
        if strategy is None:
            raise UnsupportedChannelError(
                f"Nenhuma estratégia registrada para o canal '{channel}'."
            )
        return strategy

    def execute(
        self,
        channel: NotificationChannel,
        recipient: str,
        subject: str,
        message: str,
    ) -> DeliveryResult:
        """Delega o envio para a estratégia correspondente ao canal informado."""
        strategy = self.resolve(channel)
        return strategy.send(recipient=recipient, subject=subject, message=message)
