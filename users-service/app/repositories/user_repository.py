"""Repositório de persistência isolado da regra de negócio (camada Repository / SRP)."""

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User, UserNotificationStatus


class UserRepository:
    """Responsável exclusivamente por operações CRUD na tabela `users` em users.db."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def create(self, user: User) -> User:
        """Persiste um novo usuário no banco isolado users.db."""
        self._db.add(user)
        self._db.commit()
        self._db.refresh(user)
        return user

    def list_all(self) -> list[User]:
        """Lista todos os usuários cadastrados ordenados do mais recente ao mais antigo."""
        stmt = select(User).order_by(User.id.desc())
        return list(self._db.scalars(stmt).all())

    def get_by_id(self, user_id: int) -> User | None:
        """Busca um usuário pelo identificador primário."""
        return self._db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        """Busca um usuário pelo endereço de e-mail."""
        stmt = select(User).where(User.email == email)
        return self._db.scalar(stmt)

    def update(self, user: User) -> User:
        """Persiste alterações cadastrais de um usuário existente."""
        user.updated_at = datetime.now(timezone.utc)
        self._db.add(user)
        self._db.commit()
        self._db.refresh(user)
        return user

    def update_notification_status(
        self,
        user: User,
        status: UserNotificationStatus,
        notification_id: int | None = None,
    ) -> User:
        """Atualiza o estado da notificação de boas-vindas e sua referência lógica."""
        user.notification_status = status.value
        user.notification_id = notification_id
        user.updated_at = datetime.now(timezone.utc)
        self._db.add(user)
        self._db.commit()
        self._db.refresh(user)
        return user

    def delete(self, user: User) -> None:
        """Remove definitivamente um usuário do banco isolado users.db."""
        self._db.delete(user)
        self._db.commit()
