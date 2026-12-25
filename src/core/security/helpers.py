import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta

from jose import ExpiredSignatureError, JWTError, jwt
from passlib.context import CryptContext

from src.core.config import Settings
from src.core.exceptions.exceptions import (
    ExpiredAccessTokenError,
    InvalidAccessTokenError,
)
from src.utils.enums import UserRole

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def generate_token() -> tuple[str, str]:
    raw_token = secrets.token_urlsafe(32)

    return raw_token, sha256(raw_token)


def verify_token(raw_token: str, hashed_token: str) -> bool:
    return hmac.compare_digest(sha256(raw_token), hashed_token)


def hash_password(password: str) -> str:
    return bcrypt_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt_context.verify(plain_password, hashed_password)


def create_access_token(
    *,
    user_id: int,
    role: UserRole,
    version: int,
    settings: Settings,
) -> str:
    payload = {
        "sub": str(user_id),
        "role": role,
        "version": version,
        "type": "access",
        "exp": datetime.now(UTC)
        + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRES_MINUTES),
    }

    return jwt.encode(
        payload=payload,
        key=settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_access_token(*, access_token: str, settings: Settings) -> dict:
    try:
        payload = jwt.decode(
            jwt=access_token,
            key=settings.JWT_SECRET_KEY.get_secret_value(),
            algorithms=[settings.JWT_ALGORITHM],
            options={"require": ["sub", "version", "exp"]},
        )

        if payload.get("type") != "access":
            raise InvalidAccessTokenError()

    except ExpiredSignatureError:
        raise ExpiredAccessTokenError()

    except JWTError:
        raise InvalidAccessTokenError()

    return payload
