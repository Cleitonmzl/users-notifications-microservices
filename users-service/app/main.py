"""Ponto de entrada FastAPI do microsserviço independente users-service (porta 8001)."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI

from app.config import (
    NOTIFICATIONS_SERVICE_URL,
    SERVICE_NAME,
    SERVICE_PORT,
    SERVICE_VERSION,
)
from app.controllers.user_controller import router as user_router
from app.database.connection import Base, engine
from app.models import user as _user_model  # noqa: F401 — garante registro da tabela no metadata

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    """Inicializa as tabelas no banco isolado users.db ao subir o serviço."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Users Microservice",
    description=(
        "Microsserviço independente responsável pelo gerenciamento de usuários, "
        "com banco SQLite isolado (users.db), princípio SOLID DIP e comunicação "
        "HTTP/REST resiliente com o notifications-service."
    ),
    version=SERVICE_VERSION,
    lifespan=lifespan,
)

app.include_router(user_router)


@app.get("/health", tags=["Health"], summary="Health check do users-service")
def health_check() -> dict[str, str | int]:
    """Retorna o estado de saúde do microsserviço de usuários."""
    return {
        "service": SERVICE_NAME,
        "status": "UP",
        "port": SERVICE_PORT,
        "database": "users.db (isolado)",
        "notifications_service_url": NOTIFICATIONS_SERVICE_URL,
    }
