"""Configurações isoladas do users-service."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "users.db"

SERVICE_NAME: str = os.getenv("SERVICE_NAME", "users-service")
SERVICE_VERSION: str = "1.0.0"
SERVICE_PORT: int = int(os.getenv("SERVICE_PORT", "8001"))
DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH.as_posix()}")

NOTIFICATIONS_SERVICE_URL: str = os.getenv(
    "NOTIFICATIONS_SERVICE_URL",
    "http://127.0.0.1:8002",
).rstrip("/")
HTTP_TIMEOUT_SECONDS: float = float(os.getenv("HTTP_TIMEOUT_SECONDS", "3.0"))
