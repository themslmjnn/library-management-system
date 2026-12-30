from datetime import UTC, datetime, timedelta

import structlog
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.models.activation import UserActivation
from src.auth.repositories.session import SessionRepository
from src.core.config import Settings
from src.core.email_delivery.templates.activate_account import (
    build_activate_account_email,
)
from src.core.security.helpers import generate_token
from src.emails.enums import EmailType
from src.emails.models import Email
from src.users import exceptions as user_exceptions
from src.users import schemas as user_schemas
from src.users.enums import UserRole
from src.users.models import User

logger = structlog.get_logger(__name__)


async def create_inactive_user(
    db_session: AsyncSession,
    *,
    actor_id: int,
    payload: user_schemas.CreateUserBase,
    role: UserRole,
    settings: Settings,
) -> User:
    new_user = User(
        username=payload.username,
        first_name=payload.first_name,
        last_name=payload.last_name,
        date_of_birth=payload.date_of_birth,
        email=payload.email,
        phone_number=payload.phone_number,
        role=role,
        is_active=False,
        created_by=actor_id,
    )

    db_session.add(new_user)
    await db_session.flush()

    raw_activation_token, hashed_activation_token = generate_token()
    activation_token_expires_at = datetime.now(UTC) + timedelta(
        hours=settings.ACTIVATION_TOKEN_EXPIRES_HOURS
    )

    db_session.add(
        UserActivation(
            user_id=new_user.id,
            activation_token_hash=hashed_activation_token,
            activation_token_expires_at=activation_token_expires_at,
        )
    )

    subject, html_body = build_activate_account_email(
        new_user.email, raw_activation_token, settings
    )

    db_session.add(
        Email(
            recipient_email=new_user.email,
            subject=subject,
            html_body=html_body,
            email_type=EmailType.ACCOUNT_ACTIVATION,
            triggered_by=actor_id,
        )
    )

    await db_session.commit()

    return new_user


def apply_updates(user: User, payload: BaseModel) -> bool:
    changes = {
        field: value
        for field, value in payload.model_dump(exclude_unset=True).items()
        if getattr(user, field) != value
    }
    if not changes:
        return False

    for field, value in changes.items():
        setattr(user, field, value)

    return True


async def deactivate(db_session: AsyncSession, *, actor_id: int, user: User) -> None:
    target_user_id = user.id

    if not user.is_active:
        logger.warning(
            "user_deactivation_denied",
            actor_id=actor_id,
            target_user_id=target_user_id,
            denial_reason="user_is_already_inactive",
        )

        raise user_exceptions.UserAlreadyInactiveError()

    user.is_active = False

    await SessionRepository.increment_access_token_version(db_session, target_user_id)

    await db_session.commit()

    logger.info(
        "user_deactivated",
        actor_id=actor_id,
        target_user_id=target_user_id,
    )


async def reactivate(db_session: AsyncSession, *, actor_id: int, user: User) -> None:
    target_user_id = user.id

    if user.is_active:
        logger.warning(
            "user_reactivation_denied",
            actor_id=actor_id,
            target_user_id=target_user_id,
            denial_reason="user_is_already_active",
        )

        raise user_exceptions.UserAlreadyActiveError()

    user.is_active = True

    await db_session.commit()

    logger.info(
        "user_reactivated",
        actor_id=actor_id,
        target_user_id=target_user_id,
    )
