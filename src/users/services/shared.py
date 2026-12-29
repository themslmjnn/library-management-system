from datetime import UTC, datetime, timedelta

from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.models.activation import UserActivation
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


def raise_for_unique_violation(constraint_name: str | None) -> None:
    user_exceptions.handle_username_integrity_error(constraint_name)
    user_exceptions.handle_phone_number_integrity_error(constraint_name)
    user_exceptions.handle_email_integrity_error(constraint_name)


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


async def apply_updates(
    db_session: AsyncSession, user: User, payload: BaseModel
) -> bool:
    changes = {
        field: value
        for field, value in payload.model_dump(exclude_unset=True).items()
        if getattr(user, field) != value
    }
    if not changes:
        return False

    for field, value in changes.items():
        setattr(user, field, value)

    await db_session.commit()

    return True
