"""Configurações isoladas do notifications-service."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "notifications.db"

SERVICE_NAME: str = os.getenv("SERVICE_NAME", "notifications-service")
SERVICE_VERSION: str = "1.0.0"
SERVICE_PORT: int = int(os.getenv("SERVICE_PORT", "8002"))
DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH.as_posix()}")
