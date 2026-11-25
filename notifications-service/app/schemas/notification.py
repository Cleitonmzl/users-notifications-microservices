"""DTOs Pydantic para validação de entrada e serialização de respostas REST."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.notification import NotificationChannel, NotificationStatus


class NotificationCreateRequest(BaseModel):
    """DTO de entrada para criação e disparo de uma notificação."""

    user_id: int = Field(..., ge=1, description="Identificador lógico do usuário no users-service.")
    recipient: str = Field(
        ...,
        min_length=3,
        max_length=180,
        description="Destinatário da notificação (e-mail, telefone ou token/identificador).",
        examples=["cleiton@example.com"],
    )
    channel: NotificationChannel = Field(
        default=NotificationChannel.EMAIL,
        description="Canal de entrega que definirá a Strategy executada.",
    )
    subject: str = Field(
        ...,
        min_length=2,
        max_length=150,
        description="Assunto ou título da notificação.",
        examples=["Bem-vindo à plataforma!"],
    )
    message: str = Field(
        ...,
        min_length=2,
        max_length=2000,
        description="Corpo da mensagem a ser enviada.",
        examples=["Olá Cleiton Mizael, seu cadastro foi concluído com sucesso!"],
    )


class NotificationResponse(BaseModel):
    """DTO de resposta representando uma notificação persistida."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    recipient: str
    channel: NotificationChannel
    subject: str
    message: str
    status: NotificationStatus
    strategy_used: str
    delivery_details: str
    created_at: datetime
