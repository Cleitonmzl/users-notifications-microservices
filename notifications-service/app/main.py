"""Ponto de entrada FastAPI do microsserviço independente notifications-service (porta 8002)."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI

from app.config import SERVICE_NAME, SERVICE_PORT, SERVICE_VERSION
from app.controllers.notification_controller import router as notification_router
from app.database.connection import Base, engine
from app.models import notification as _notification_model  # noqa: F401 — garante registro da tabela no metadata

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    """Inicializa as tabelas no banco isolado notifications.db ao subir o serviço."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Notifications Microservice",
    description=(
        "Microsserviço independente responsável pelo envio e registro de notificações "
        "(EMAIL, SMS e PUSH) utilizando o padrão Strategy e banco SQLite isolado."
    ),
    version=SERVICE_VERSION,
    lifespan=lifespan,
)

app.include_router(notification_router)


@app.get("/health", tags=["Health"], summary="Health check do notifications-service")
def health_check() -> dict[str, str | int]:
    """Retorna o estado de saúde do microsserviço de notificações."""
    return {
        "service": SERVICE_NAME,
        "status": "UP",
        "port": SERVICE_PORT,
        "database": "notifications.db (isolado)",
    }
