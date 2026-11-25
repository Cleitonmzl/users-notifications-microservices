"""Repositório de persistência isolado da regra de negócio (camada Repository / SRP)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.notification import Notification


class NotificationRepository:
    """Responsável exclusivamente por operações CRUD na tabela `notifications`."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def create(self, notification: Notification) -> Notification:
        """Persiste uma nova notificação no banco isolado notifications.db."""
        self._db.add(notification)
        self._db.commit()
        self._db.refresh(notification)
        return notification

    def list_all(self, user_id: int | None = None) -> list[Notification]:
        """Retorna todas as notificações, com filtro opcional por user_id."""
        stmt = select(Notification).order_by(Notification.id.desc())
        if user_id is not None:
            stmt = stmt.where(Notification.user_id == user_id)
        return list(self._db.scalars(stmt).all())

    def get_by_id(self, notification_id: int) -> Notification | None:
        """Busca uma notificação específica pelo seu identificador primário."""
        return self._db.get(Notification, notification_id)
