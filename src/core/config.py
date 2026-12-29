from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, SecretStr, StringConstraints
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="forbid",
        env_ignore_empty=True,
    )

    # APPLICATION
    ENVIRONMENT: Literal["development"]
    APP_NAME: str = "Avesto LMS"
    APP_URL: str = "http://localhost:8000"

    # DATABASE
    DB_HOST: NonEmptyStr
    DB_PORT: int = Field(ge=1, le=65535)
    DB_USER: NonEmptyStr
    DB_PASSWORD: SecretStr
    DB_NAME: NonEmptyStr

    DB_POOL_TIMEOUT: int = Field(ge=1, le=30, default=5)

    # JWT
    JWT_ALGORITHM: Literal["HS256"] = "HS256"
    JWT_SECRET_KEY: SecretStr = Field(min_length=32)
    ACCESS_TOKEN_EXPIRES_MINUTES: int = Field(ge=15, le=60, default=30)

    # TOKENS
    ACTIVATION_TOKEN_EXPIRES_HOURS: int = Field(ge=2, le=72, default=48)
    PASSWORD_RESET_TOKEN_EXPIRES_MINUTES: int = Field(ge=15, le=60, default=30)

    # EMAIL WORKER
    EMAIL_WORKER_INTERVAL: int = Field(ge=1, default=60)
    EMAIL_WORKER_BATCH_SIZE: int = Field(ge=1, le=50, default=10)

    # EMAIL
    MAIL_FROM: str = "noreply@avesto.local"
    MAIL_FROM_NAME: NonEmptyStr

    # MAILTRAP
    MAILTRAP_HOST: NonEmptyStr
    MAILTRAP_PORT: int = Field(ge=1, le=65535)
    MAILTRAP_USERNAME: SecretStr
    MAILTRAP_PASSWORD: SecretStr

    @property
    def DATABASE_URL(self) -> str:
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.DB_USER,
            password=self.DB_PASSWORD.get_secret_value(),
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME,
        ).render_as_string(hide_password=False)


@lru_cache
def get_settings() -> Settings:
    return Settings()
