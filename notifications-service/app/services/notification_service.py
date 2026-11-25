"""Serviço de domínio responsável por validações, despacho via Strategy e persistência."""

from app.models.notification import Notification, NotificationChannel
from app.repositories.notification_repository import NotificationRepository
from app.schemas.notification import NotificationCreateRequest
from app.strategies.context import NotificationStrategyContext, UnsupportedChannelError


class InvalidNotificationError(ValueError):
    """Erro de regra de negócio para dados inválidos de notificação."""


class NotificationNotFoundError(LookupError):
    """Erro de domínio quando uma notificação não é encontrada."""


class NotificationService:
    """Camada Service do notifications-service (SRP).

    Concentra regras de validação, orquestra o envio pelo padrão Strategy
    e delega a persistência ao NotificationRepository, sem acoplamento com HTTP.
    """

    def __init__(
        self,
        repository: NotificationRepository,
        strategy_context: NotificationStrategyContext,
    ) -> None:
        self._repository = repository
        self._strategy_context = strategy_context

    def _validate_recipient(self, channel: NotificationChannel, recipient: str) -> None:
        """Valida regras de negócio específicas do destinatário por canal."""
        cleaned = recipient.strip()
        if not cleaned:
            raise InvalidNotificationError("O destinatário (recipient) não pode estar vazio.")

        if channel == NotificationChannel.EMAIL and "@" not in cleaned:
            raise InvalidNotificationError(
                "Para o canal EMAIL, o destinatário deve ser um endereço de e-mail válido."
            )

        if channel == NotificationChannel.SMS:
            digits = [char for char in cleaned if char.isdigit()]
            if len(digits) < 8:
                raise InvalidNotificationError(
                    "Para o canal SMS, o destinatário deve conter um número de telefone válido."
                )

    def create_and_send(self, payload: NotificationCreateRequest) -> Notification:
        """Valida, executa a Strategy do canal e persiste o registro da notificação."""
        self._validate_recipient(payload.channel, payload.recipient)

        try:
            delivery = self._strategy_context.execute(
                channel=payload.channel,
                recipient=payload.recipient.strip(),
                subject=payload.subject.strip(),
                message=payload.message.strip(),
            )
        except UnsupportedChannelError as exc:
            raise InvalidNotificationError(str(exc)) from exc

        notification = Notification(
            user_id=payload.user_id,
            recipient=payload.recipient.strip(),
            channel=payload.channel.value,
            subject=payload.subject.strip(),
            message=payload.message.strip(),
            status=delivery.status.value,
            strategy_used=delivery.strategy_used,
            delivery_details=delivery.delivery_details,
        )
        return self._repository.create(notification)

    def list_notifications(self, user_id: int | None = None) -> list[Notification]:
        """Lista notificações registradas, filtrando opcionalmente por user_id."""
        return self._repository.list_all(user_id=user_id)

    def get_notification_by_id(self, notification_id: int) -> Notification:
        """Recupera uma notificação por ID ou lança erro de domínio."""
        notification = self._repository.get_by_id(notification_id)
        if notification is None:
            raise NotificationNotFoundError(
                f"Notificação com ID {notification_id} não encontrada."
            )
        return notification
