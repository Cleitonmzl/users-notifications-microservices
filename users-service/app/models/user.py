"""Entidade ORM User e enums de domínio do users-service."""

from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class PreferredChannel(str, Enum):
    """Canais preferidos para envio da notificação de boas-vindas."""

    EMAIL = "EMAIL"
    SMS = "SMS"
    PUSH = "PUSH"


class UserNotificationStatus(str, Enum):
    """Estado da notificação de boas-vindas associada ao cadastro do usuário."""

    ENVIADA = "ENVIADA"
    PENDENTE_ENVIO = "PENDENTE_ENVIO"


class User(Base):
    """Entidade persistida exclusivamente no banco isolado users.db."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(180), unique=True, nullable=False, index=True)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    preferred_channel: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=PreferredChannel.EMAIL.value,
    )
    notification_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=UserNotificationStatus.PENDENTE_ENVIO.value,
    )
    notification_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
