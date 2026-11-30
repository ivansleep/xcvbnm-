# Конфигурация gateway: адрес и таймаут storage только из окружения.
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_port: int = 8000
    log_level: str = "INFO"
    storage_base_url: str = "http://localhost:8001"
    storage_timeout: float = 5.0


settings = Settings()
