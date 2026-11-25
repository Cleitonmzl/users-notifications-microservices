"""Entidade ORM Notification e enums de domínio do notifications-service."""

from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class NotificationChannel(str, Enum):
    """Canais suportados pelo padrão Strategy para despacho de notificações."""

    EMAIL = "EMAIL"
    SMS = "SMS"
    PUSH = "PUSH"


class NotificationStatus(str, Enum):
    """Estados possíveis do processamento de uma notificação."""

    ENVIADA = "ENVIADA"
    FALHA = "FALHA"


class Notification(Base):
    """Entidade persistida exclusivamente no banco isolado notifications.db."""

    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    recipient: Mapped[str] = mapped_column(String(180), nullable=False)
    channel: Mapped[str] = mapped_column(String(20), nullable=False)
    subject: Mapped[str] = mapped_column(String(150), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=NotificationStatus.ENVIADA.value,
    )
    strategy_used: Mapped[str] = mapped_column(String(60), nullable=False)
    delivery_details: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
