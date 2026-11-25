"""DTOs Pydantic para validação de entrada e serialização de respostas REST."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.user import PreferredChannel, UserNotificationStatus


class UserCreateRequest(BaseModel):
    """DTO de entrada para cadastro de um novo usuário."""

    name: str = Field(
        ...,
        min_length=2,
        max_length=120,
        description="Nome completo do usuário.",
        examples=["Cleiton Mizael"],
    )
    email: EmailStr = Field(
        ...,
        description="E-mail único do usuário.",
        examples=["cleiton@example.com"],
    )
    phone: str | None = Field(
        default=None,
        max_length=30,
        description="Telefone do usuário (obrigatório quando preferred_channel = SMS).",
        examples=["+5581999990001"],
    )
    preferred_channel: PreferredChannel = Field(
        default=PreferredChannel.EMAIL,
        description="Canal preferido para a notificação de boas-vindas (EMAIL, SMS ou PUSH).",
    )


class UserUpdateRequest(BaseModel):
    """DTO de entrada para atualização parcial ou completa de dados do usuário."""

    name: str | None = Field(default=None, min_length=2, max_length=120)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=30)
    preferred_channel: PreferredChannel | None = None


class UserResponse(BaseModel):
    """DTO de resposta representando um usuário persistido em users.db."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    phone: str | None
    preferred_channel: PreferredChannel
    notification_status: UserNotificationStatus
    notification_id: int | None
    created_at: datetime
    updated_at: datetime


class UserCreateResponse(BaseModel):
    """DTO de resposta do cadastro, incluindo aviso explícito em modo de tolerância a falhas."""

    user: UserResponse
    warning: str | None = Field(
        default=None,
        description="Aviso retornado quando o notifications-service está indisponível.",
    )
