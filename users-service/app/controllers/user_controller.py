"""Controller REST de usuários — expõe endpoints HTTP e injeta dependências sem regra de negócio."""

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.clients.notification_client_interface import NotificationClientInterface
from app.clients.notification_http_client import NotificationHttpClient
from app.database.connection import get_db
from app.repositories.user_repository import UserRepository
from app.schemas.user import (
    UserCreateRequest,
    UserCreateResponse,
    UserResponse,
    UserUpdateRequest,
)
from app.services.user_service import (
    InvalidUserDataError,
    NotificationAlreadySentError,
    NotificationServiceUnavailableError,
    UserAlreadyExistsError,
    UserNotFoundError,
    UserService,
)

router = APIRouter(prefix="/users", tags=["Users"])


def get_notification_client() -> NotificationClientInterface:
    """Fornece a implementação concreta do cliente sob o contrato da interface (DIP)."""
    return NotificationHttpClient()


def get_user_service(
    db: Session = Depends(get_db),
    notification_client: NotificationClientInterface = Depends(get_notification_client),
) -> UserService:
    """Monta o grafo de dependências da camada Service com injeção da abstração DIP."""
    repository = UserRepository(db)
    return UserService(repository=repository, notification_client=notification_client)


@router.post(
    "",
    response_model=UserCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Cadastrar usuário e disparar notificação de boas-vindas",
)
def create_user(
    payload: UserCreateRequest,
    service: UserService = Depends(get_user_service),
) -> UserCreateResponse:
    """Cadastra usuário em users.db e comunica com notifications-service (com fallback resiliente)."""
    try:
        outcome = service.create_user(payload)
        return UserCreateResponse(
            user=UserResponse.model_validate(outcome.user),
            warning=outcome.warning,
        )
    except UserAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except InvalidUserDataError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get(
    "",
    response_model=list[UserResponse],
    status_code=status.HTTP_200_OK,
    summary="Listar usuários cadastrados",
)
def list_users(
    service: UserService = Depends(get_user_service),
) -> list[UserResponse]:
    """Lista todos os usuários armazenados no banco isolado users.db."""
    users = service.list_users()
    return [UserResponse.model_validate(user) for user in users]


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Consultar usuário por ID",
)
def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    """Busca um usuário específico pelo ID."""
    try:
        user = service.get_user_by_id(user_id)
        return UserResponse.model_validate(user)
    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Atualizar dados de um usuário",
)
def update_user(
    user_id: int,
    payload: UserUpdateRequest,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    """Atualiza os dados cadastrais de um usuário existente."""
    try:
        user = service.update_user(user_id, payload)
        return UserResponse.model_validate(user)
    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except UserAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except InvalidUserDataError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remover usuário por ID",
)
def delete_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
) -> Response:
    """Exclui um usuário do banco isolado users.db."""
    try:
        service.delete_user(user_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.post(
    "/{user_id}/retry-notification",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Reenviar notificação pendente de um usuário",
)
def retry_user_notification(
    user_id: int,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    """Tenta reenviar a notificação de boas-vindas de usuários com status PENDENTE_ENVIO."""
    try:
        user = service.retry_notification(user_id)
        return UserResponse.model_validate(user)
    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except NotificationAlreadySentError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except NotificationServiceUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
