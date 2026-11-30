# Конфигурация storage: читается из окружения через pydantic-settings.
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_port: int = 8001
    log_level: str = "INFO"


settings = Settings()
