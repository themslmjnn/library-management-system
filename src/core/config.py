import os
from typing import Annotated, Literal
from urllib.parse import quote

from pydantic import Field, StringConstraints, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV = os.getenv("ENVIRONMENT", "development")
_ENV_FILE = ".env.test" if _ENV == "test" else ".env"

NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
        env_ignore_empty=True,
    )

    ENVIRONMENT: Literal["development", "test"]

    APP_NAME: str = "Meridian AMS"
    APP_URL: str = "http://localhost:8000"

    DB_HOST: NonEmptyStr
    DB_PORT: int = Field(ge=1, le=65535, default=5432)
    DB_USER: NonEmptyStr
    DB_PASSWORD: str
    DB_NAME: NonEmptyStr

    REDIS_HOST: NonEmptyStr = "localhost"
    REDIS_PORT: int = Field(ge=1, le=65535, default=6379)
    REDIS_PASSWORD: str | None = None
    REDIS_DB: int = Field(ge=0)

    JWT_ALGORITHM = "HS256"
    JWT_SECRET_KEY: str

    ACCESS_TOKEN_EXPIRES_MINUTES: int = Field(ge=15, le=30, default=15)
    REFRESH_TOKEN_EXPIRES_DAYS: int = Field(ge=7, le=30, default=7)

    ACTIVATION_TOKEN_EXPIRES_HOURS: int = Field(ge=1, le=168, default=48)
    EMAIL_CHANGE_TOKEN_EXPIRES_MINUTES: int = Field(ge=1, le=60, default=15)
    RESET_PASSWORD_TOKEN_EXPIRES_MINUTES: int = Field(ge=1, le=120, default=60)

    EMAIL_WORKER_INTERVAL: int = Field(ge=1, default=60)
    EMAIL_WORKER_BATCH_SIZE: int = Field(ge=1, le=100, default=10)

    MAIL_FROM: str = "noreply@meridian.local"
    MAIL_FROM_NAME: str = "Avesto LMS"
    MAILTRAP_HOST: str = "sandbox.smtp.mailtrap.io"
    MAILTRAP_PORT: int = Field(ge=1, le=65535, default=587)
    MAILTRAP_USERNAME: str | None = None
    MAILTRAP_PASSWORD: str | None = None

    @field_validator("JWT_SECRET_KEY")
    @classmethod
    def validate_jwt_secret_key(cls, v: str) -> str:
        if len(v) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters")
        return v

    @property
    def DATABASE_URL(self) -> str:
        """Async SQLAlchemy URL. Computed on access; credentials are percent-encoded."""

        return (
            f"postgresql+asyncpg://{quote(self.DB_USER, safe='')}"
            f":{quote(self.DB_PASSWORD.get_secret_value(), safe='')}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{quote(self.DB_NAME, safe='')}"
        )

    @property
    def REDIS_URL(self) -> str:
        """Redis URL. Computed on access; password is percent-encoded."""

        if self.REDIS_PASSWORD:
            password = quote(self.REDIS_PASSWORD.get_secret_value(), safe="")

            return f"redis://:{password}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"


settings = Settings()
