from functools import lru_cache
from typing import Literal

from pydantic import PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения, загружаемые из переменных окружения и .env."""

    app_name: str = "Library Catalog API"
    environment: Literal["development", "staging", "production"]
    debug: bool
    database_url: PostgresDsn
    database_pool_size: int = 20
    docs_url: str | None = "/docs"
    redoc_url: str | None = "/redoc"
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]
    open_library_base_url: str = "https://openlibrary.org"
    openlibrary_timeout: float = 10.0

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )

    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"

    @property
    def is_production(self) -> bool:
        """Проверить, запущено ли приложение в production-окружении."""
        return self.environment == "production"

    @property
    def database_url_str(self) -> str:
        """Вернуть строку подключения к БД в виде str."""
        return str(self.database_url)


@lru_cache
def get_settings() -> Settings:
    """Получить закэшированный экземпляр настроек приложения."""
    return Settings() # type: ignore[call-arg]


settings = get_settings()
