"""Camada Service do users-service — regras de negócio, DIP e tolerância a falhas."""

from dataclasses import dataclass

from app.clients.notification_client_interface import NotificationClientInterface
from app.models.user import PreferredChannel, User, UserNotificationStatus
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreateRequest, UserUpdateRequest


class UserAlreadyExistsError(ValueError):
    """Lançada quando já existe usuário cadastrado com o mesmo e-mail."""


class UserNotFoundError(LookupError):
    """Lançada quando o usuário solicitado não existe no banco local."""


class InvalidUserDataError(ValueError):
    """Lançada quando uma regra de validação de domínio falha."""


class NotificationAlreadySentError(ValueError):
    """Lançada ao tentar reenviar notificação de um usuário já notificado."""


class NotificationServiceUnavailableError(RuntimeError):
    """Lançada no retry explícito quando o notifications-service segue indisponível."""


@dataclass(frozen=True)
class UserCreationOutcome:
    """Resultado do caso de uso de criação de usuário (usuário + aviso opcional)."""

    user: User
    warning: str | None = None


class UserService:
    """Serviço de domínio responsável por regras de negócio e orquestração (SRP + DIP).

    Princípio DIP (Dependency Inversion Principle):
    `UserService` depende exclusivamente da abstração `NotificationClientInterface`,
    recebida via injeção de dependência no construtor, sem acoplamento com `httpx`.
    """

    def __init__(
        self,
        repository: UserRepository,
        notification_client: NotificationClientInterface,
    ) -> None:
        self._repository = repository
        self._notification_client = notification_client

    def _validate_channel_requirements(
        self,
        channel: PreferredChannel,
        phone: str | None,
    ) -> None:
        """Valida regras de domínio para o canal de notificação escolhido."""
        if channel == PreferredChannel.SMS:
            digits = [char for char in (phone or "") if char.isdigit()]
            if len(digits) < 8:
                raise InvalidUserDataError(
                    "Para o canal SMS, é obrigatório informar um telefone válido no campo 'phone'."
                )

    def _resolve_recipient(self, user: User) -> str:
        """Define o destinatário adequado ao canal preferido do usuário."""
        if user.preferred_channel == PreferredChannel.SMS.value and user.phone:
            return user.phone
        return user.email

    def create_user(self, payload: UserCreateRequest) -> UserCreationOutcome:
        """Cadastra o usuário e tenta notificar o notifications-service de forma resiliente.

        Caso o notifications-service esteja fora do ar ou dê timeout, o cadastro
        conclui normalmente com status `PENDENTE_ENVIO` e aviso informativo.
        """
        normalized_email = str(payload.email).strip().lower()
        cleaned_phone = payload.phone.strip() if payload.phone else None

        if self._repository.get_by_email(normalized_email) is not None:
            raise UserAlreadyExistsError(
                f"Já existe um usuário cadastrado com o e-mail '{normalized_email}'."
            )

        self._validate_channel_requirements(payload.preferred_channel, cleaned_phone)

        user = User(
            name=payload.name.strip(),
            email=normalized_email,
            phone=cleaned_phone,
            preferred_channel=payload.preferred_channel.value,
            notification_status=UserNotificationStatus.PENDENTE_ENVIO.value,
            notification_id=None,
        )
        created_user = self._repository.create(user)

        dispatch = self._notification_client.send_welcome_notification(
            user_id=created_user.id,
            recipient=self._resolve_recipient(created_user),
            channel=created_user.preferred_channel,
            subject="Bem-vindo à plataforma!",
            message=f"Olá {created_user.name}, seu cadastro foi realizado com sucesso.",
        )

        if dispatch.delivered:
            updated_user = self._repository.update_notification_status(
                user=created_user,
                status=UserNotificationStatus.ENVIADA,
                notification_id=dispatch.notification_id,
            )
            return UserCreationOutcome(user=updated_user, warning=None)

        warning = (
            "Usuário cadastrado com sucesso, mas o serviço de notificações está "
            "indisponível no momento. Status registrado como PENDENTE_ENVIO."
        )
        return UserCreationOutcome(user=created_user, warning=warning)

    def list_users(self) -> list[User]:
        """Retorna todos os usuários cadastrados no banco isolado users.db."""
        return self._repository.list_all()

    def get_user_by_id(self, user_id: int) -> User:
        """Busca um usuário pelo ID ou lança erro de domínio."""
        user = self._repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(f"Usuário com ID {user_id} não encontrado.")
        return user

    def update_user(self, user_id: int, payload: UserUpdateRequest) -> User:
        """Atualiza os dados cadastrais de um usuário preservando integridade de domínio."""
        user = self.get_user_by_id(user_id)

        new_email = str(payload.email).strip().lower() if payload.email is not None else user.email
        if new_email != user.email and self._repository.get_by_email(new_email) is not None:
            raise UserAlreadyExistsError(
                f"Já existe outro usuário cadastrado com o e-mail '{new_email}'."
            )

        new_channel = (
            payload.preferred_channel
            if payload.preferred_channel is not None
            else PreferredChannel(user.preferred_channel)
        )
        new_phone = (
            payload.phone.strip() if payload.phone is not None else user.phone
        )
        self._validate_channel_requirements(new_channel, new_phone)

        if payload.name is not None:
            user.name = payload.name.strip()
        user.email = new_email
        user.phone = new_phone
        user.preferred_channel = new_channel.value

        return self._repository.update(user)

    def delete_user(self, user_id: int) -> None:
        """Remove um usuário existente do banco local users.db."""
        user = self.get_user_by_id(user_id)
        self._repository.delete(user)

    def retry_notification(self, user_id: int) -> User:
        """Reenvia a notificação de boas-vindas de um usuário com status PENDENTE_ENVIO."""
        user = self.get_user_by_id(user_id)

        if user.notification_status == UserNotificationStatus.ENVIADA.value:
            raise NotificationAlreadySentError(
                f"A notificação de boas-vindas do usuário ID {user_id} já foi enviada."
            )

        dispatch = self._notification_client.send_welcome_notification(
            user_id=user.id,
            recipient=self._resolve_recipient(user),
            channel=user.preferred_channel,
            subject="Bem-vindo à plataforma!",
            message=f"Olá {user.name}, seu cadastro foi realizado com sucesso.",
        )

        if not dispatch.delivered:
            raise NotificationServiceUnavailableError(
                dispatch.error_message
                or "O serviço de notificações continua indisponível no momento."
            )

        return self._repository.update_notification_status(
            user=user,
            status=UserNotificationStatus.ENVIADA,
            notification_id=dispatch.notification_id,
        )
