"""Controller REST de notificações — expõe endpoints HTTP sem regra de negócio."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.repositories.notification_repository import NotificationRepository
from app.schemas.notification import NotificationCreateRequest, NotificationResponse
from app.services.notification_service import (
    InvalidNotificationError,
    NotificationNotFoundError,
    NotificationService,
)
from app.strategies.context import NotificationStrategyContext

router = APIRouter(prefix="/notifications", tags=["Notifications"])


def get_notification_service(db: Session = Depends(get_db)) -> NotificationService:
    """Monta o grafo de dependências da camada Service para cada requisição."""
    repository = NotificationRepository(db)
    strategy_context = NotificationStrategyContext()
    return NotificationService(repository=repository, strategy_context=strategy_context)


@router.post(
    "",
    response_model=NotificationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Criar e enviar uma notificação",
)
def create_notification(
    payload: NotificationCreateRequest,
    service: NotificationService = Depends(get_notification_service),
) -> NotificationResponse:
    """Recebe o DTO, delega à camada Service e traduz exceções de domínio para HTTP."""
    try:
        notification = service.create_and_send(payload)
        return NotificationResponse.model_validate(notification)
    except InvalidNotificationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get(
    "",
    response_model=list[NotificationResponse],
    status_code=status.HTTP_200_OK,
    summary="Listar notificações registradas",
)
def list_notifications(
    user_id: int | None = Query(
        default=None,
        ge=1,
        description="Filtrar notificações pelo ID lógico do usuário.",
    ),
    service: NotificationService = Depends(get_notification_service),
) -> list[NotificationResponse]:
    """Lista todas as notificações persistidas no banco isolado notifications.db."""
    notifications = service.list_notifications(user_id=user_id)
    return [NotificationResponse.model_validate(item) for item in notifications]


@router.get(
    "/{notification_id}",
    response_model=NotificationResponse,
    status_code=status.HTTP_200_OK,
    summary="Consultar notificação por ID",
)
def get_notification(
    notification_id: int,
    service: NotificationService = Depends(get_notification_service),
) -> NotificationResponse:
    """Busca uma notificação específica por ID."""
    try:
        notification = service.get_notification_by_id(notification_id)
        return NotificationResponse.model_validate(notification)
    except NotificationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
