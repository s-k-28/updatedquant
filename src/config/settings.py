"""Application configuration management.

Loads settings from environment variables and a local `.env` file.
Environment variables take precedence over `.env` values.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


def _load_dotenv(path: str = ".env") -> None:
    """Lightweight .env loader used when python-dotenv is unavailable."""
    env_path = Path(path)
    if not env_path.exists():
        return

    for line in env_path.read_text(encoding="utf-8").splitlines():
        clean = line.strip()
        if not clean or clean.startswith("#") or "=" not in clean:
            continue
        key, value = clean.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Runtime settings for the trading system."""

    app_name: str = "updatedquant"
    environment: str = "dev"
    log_level: str = "INFO"
    data_dir: str = "data"
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "updatedquant"
    db_user: str = "postgres"
    db_password: str = "postgres"
    api_key: str = ""

    @property
    def database_url(self) -> str:
        """Build SQLAlchemy-compatible PostgreSQL connection URL."""
        return f"postgresql+psycopg2://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return memoized settings instance to avoid repeated parsing."""
    return Settings(
        app_name=os.getenv("APP_NAME", "updatedquant"),
        environment=os.getenv("ENVIRONMENT", "dev"),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        data_dir=os.getenv("DATA_DIR", "data"),
        db_host=os.getenv("DB_HOST", "localhost"),
        db_port=int(os.getenv("DB_PORT", "5432")),
        db_name=os.getenv("DB_NAME", "updatedquant"),
        db_user=os.getenv("DB_USER", "postgres"),
        db_password=os.getenv("DB_PASSWORD", "postgres"),
        api_key=os.getenv("API_KEY", ""),
    )
