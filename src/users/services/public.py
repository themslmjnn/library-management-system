import structlog
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import exceptions as auth_exceptions
from src.auth.repositories.session import SessionRepository
from src.core.config import Settings
from src.core.email_delivery.service import send_email_in_background
from src.core.email_delivery.templates.account_created import (
    send_account_created_notification,
)
from src.core.security.helpers import hash_password, verify_password
from src.core.utils.helpers import get_integrity_error_constraint_name
from src.emails.utils.enums import EmailType
from src.users import exceptions as user_exceptions
from src.users import schemas as user_schemas
from src.users.models import User
from src.users.repository import UserRepository
from src.utils.enums import UserRole

logger = structlog.get_logger(__name__)


async def create_account(
    db_session: AsyncSession, payload: user_schemas.CreateUserAdmin, settings: Settings
) -> User:
    try:
        new_user = User(
            username=payload.username,
            first_name=payload.first_name,
            last_name=payload.last_name,
            date_of_birth=payload.date_of_birth,
            email=payload.email,
            phone_number=payload.phone_number,
            password_hash=hash_password(payload.password),
            role=UserRole.member,
            is_active=False,
        )

        db_session.add(new_user)
        await db_session.flush()

        new_user_id = new_user.id
        new_user_email = new_user.email

        send_email_in_background(
            send_account_created_notification(new_user_email, settings),
            email_type=EmailType.ACCOUNT_ACTIVATION,
        )

        await db_session.commit()

    except IntegrityError as exc:
        await db_session.rollback()

        constraint_name = get_integrity_error_constraint_name(exc)

        logger.warning(
            "account_creation_failed",
            failure_reason="integrity_error",
            constraint_name=constraint_name,
        )

        user_exceptions.handle_username_integrity_error(constraint_name)
        user_exceptions.handle_phone_number_integrity_error(constraint_name)
        user_exceptions.handle_email_integrity_error(constraint_name)

        raise

    logger.info("account_created", new_user_id=new_user_id)

    return new_user


async def get_my_profile(
    db_session: AsyncSession, user_id: int
) -> user_schemas.UserResponseMeDetailed:
    user = await UserRepository.get_by_id(db_session, user_id)
    if user is None:
        raise user_exceptions.UserNotFoundError()

    return user


async def update_my_identity(
    db_session: AsyncSession,
    user_id: int,
    payload: user_schemas.UpdateUserIdentityAdmin,
) -> None:
    user = await UserRepository.get_by_id(
        db_session,
        user_id=user_id,
        excluded_roles=frozenset({UserRole.member}),
    )
    if user is None:
        raise user_exceptions.UserNotFoundError()

    if not payload.model_dump(exclude_unset=True):
        return

    try:
        is_new_value = False

        for field, value in payload.model_dump(exclude_unset=True).items():
            if getattr(user, field) != value:
                setattr(user, field, value)

                is_new_value = True

        if not is_new_value:
            return

        await db_session.commit()

    except IntegrityError as exc:
        await db_session.rollback()

        constraint_name = get_integrity_error_constraint_name(exc)

        logger.warning(
            "updating_user_identity_failed",
            user_id=user_id,
            failure_reason="integrity_error",
            constraint_name=constraint_name,
            method="self_service",
        )

        raise

    logger.info(
        "user_identity_updated",
        user_id=user_id,
        method="self_service",
    )


async def update_my_credentials(
    db_session: AsyncSession,
    user_id: int,
    payload: user_schemas.UpdateUserCredentialsAdmin,
) -> None:
    user = await UserRepository.get_by_id(
        db_session,
        user_id=user_id,
        excluded_roles=frozenset({UserRole.member}),
    )
    if user is None:
        raise user_exceptions.UserNotFoundError()

    if not payload.model_dump(exclude_unset=True):
        return

    try:
        is_new_value = False

        for field, value in payload.model_dump(exclude_unset=True).items():
            if getattr(user, field) != value:
                setattr(user, field, value)

                is_new_value = True

        if not is_new_value:
            return

        await db_session.commit()

    except IntegrityError as exc:
        await db_session.rollback()

        constraint_name = get_integrity_error_constraint_name(exc)

        logger.warning(
            "updating_user_credentials_failed",
            user_id=user_id,
            failure_reason="integrity_error",
            constraint_name=constraint_name,
            method="self_service",
        )

        raise

    logger.info(
        "user_credentials_updated",
        user_id=user_id,
        method="self_service",
    )


async def update_my_password(
    db_session: AsyncSession,
    user_id: int,
    payload: user_schemas.UpdateMyPassword,
) -> None:
    user = await UserRepository.get_by_id(
        db_session,
        user_id=user_id,
        excluded_roles=frozenset({UserRole.member}),
    )
    if user is None:
        raise user_exceptions.UserNotFoundError()

    is_current_password_valid = verify_password(
        payload.current_password, user.password_hash
    )

    if not is_current_password_valid:
        logger.warning(
            "password_change_denied",
            user_id=user_id,
            denial_reason="incorrect_current_password",
            method="self_service",
        )

        raise auth_exceptions.IncorrectCurrentPasswordError()

    if payload.current_password == payload.new_password:
        raise auth_exceptions.SamePasswordError()

    user.password_hash = hash_password(payload.new_password)

    await SessionRepository.increment_access_token_version(db_session, user_id)

    await db_session.commit()

    logger.info(
        "password_updated",
        user_id=user_id,
        method="self_service",
    )
