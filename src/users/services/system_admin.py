from datetime import UTC, datetime, timedelta

import structlog
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.models.activation import UserActivation
from src.auth.repositories.session import SessionRepository
from src.core.config import Settings
from src.core.email_delivery.templates.activate_account import (
    build_activate_account_email,
)
from src.core.pagination.schemas import PaginatedResponse
from src.core.pagination.utils import calculate_has_more
from src.core.security.helpers import generate_token
from src.core.utils.enums import OrderBy
from src.core.utils.helpers import get_integrity_error_constraint_name
from src.emails.models import Email
from src.users import schemas as user_schemas
from src.users.models.user import User
from src.users.repository import UserRepository
from src.users.utils import exceptions as user_exceptions
from src.users.utils.enums import UserSortField
from src.utils.enums import EmailType, UserRole

logger = structlog.get_logger(__name__)


async def create_user(
    db_session: AsyncSession,
    *,
    actor_id: int,
    payload: user_schemas.CreateUserAdmin,
    settings: Settings,
) -> User:
    try:
        new_user = User(
            username=payload.username,
            first_name=payload.first_name,
            last_name=payload.last_name,
            date_of_birth=payload.date_of_birth,
            email=payload.email,
            phone_number=payload.phone_number,
            role=payload.role,
            is_active=False,
            created_by=actor_id,
        )

        db_session.add(new_user)
        await db_session.flush()

        new_user_id = new_user.id
        new_user_email = new_user.email

        raw_activation_token, hashed_activation_token = generate_token()
        activation_token_expires_at = datetime.now(UTC) + timedelta(
            hours=settings.ACTIVATION_TOKEN_EXPIRES_HOURS
        )

        db_session.add(
            UserActivation(
                user_id=new_user_id,
                activation_token_hash=hashed_activation_token,
                activation_token_expires_at=activation_token_expires_at,
            )
        )

        subject, html_body = build_activate_account_email(
            new_user_email, raw_activation_token, settings
        )

        db_session.add(
            Email(
                recipient_email=new_user_email,
                subject=subject,
                html_body=html_body,
                email_type=EmailType.ACCOUNT_ACTIVATION,
                triggered_by=actor_id,
            )
        )

        await db_session.commit()

    except IntegrityError as exc:
        await db_session.rollback()

        constraint_name = get_integrity_error_constraint_name(exc)

        logger.warning(
            "user_creation_failed",
            actor_id=actor_id,
            failure_reason="integrity_error",
            constraint_name=constraint_name,
        )

        user_exceptions.handle_username_integrity_error(constraint_name)
        user_exceptions.handle_phone_number_integrity_error(constraint_name)
        user_exceptions.handle_email_integrity_error(constraint_name)

        raise

    logger.info(
        "user_created",
        actor_id=actor_id,
        new_user_id=new_user_id,
    )

    return new_user


async def list_users(
    db_session: AsyncSession,
    *,
    skip: int,
    limit: int,
    filters: user_schemas.UserFilters,
    sort_by: UserSortField,
    order: OrderBy,
) -> PaginatedResponse[User]:
    users, total = await UserRepository.list_users(
        db_session,
        skip=skip,
        limit=limit,
        filters=filters,
        sort_by=sort_by,
        order=order,
    )

    return PaginatedResponse(
        items=users,
        total=total,
        skip=skip,
        limit=limit,
        has_more=calculate_has_more(skip, limit, total),
    )


async def get_user(
    db_session: AsyncSession, user_id: int
) -> user_schemas.UserResponseDetailed:
    user = await UserRepository.get_by_id(
        db_session, user_id, excluded_roles=frozenset({UserRole.system_admin})
    )
    if user is None:
        raise user_exceptions.UserNotFoundError()

    return user


async def update_user_identity(
    db_session: AsyncSession,
    *,
    actor_id: int,
    target_user_id: int,
    payload: user_schemas.UpdateUserIdentityAdmin,
) -> None:
    user = await UserRepository.get_by_id(
        db_session,
        user_id=target_user_id,
        excluded_roles=frozenset({UserRole.system_admin}),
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
            actor_id=actor_id,
            target_user_id=target_user_id,
            failure_reason="integrity_error",
            constraint_name=constraint_name,
        )

        raise

    logger.info(
        "user_identity_updated",
        actor_id=actor_id,
        target_user_id=target_user_id,
        method="admin_update",
    )


async def update_user_credentials(
    db_session: AsyncSession,
    *,
    actor_id: int,
    target_user_id: int,
    payload: user_schemas.UpdateUserCredentialsAdmin,
) -> None:
    user = await UserRepository.get_by_id(
        db_session,
        user_id=target_user_id,
        excluded_roles=frozenset({UserRole.system_admin}),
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
            actor_id=actor_id,
            target_user_id=target_user_id,
            failure_reason="integrity_error",
            constraint_name=constraint_name,
        )

        user_exceptions.handle_username_integrity_error(constraint_name)
        user_exceptions.handle_email_integrity_error(constraint_name)
        user_exceptions.handle_phone_number_integrity_error(constraint_name)

        raise

    logger.info(
        "user_credentials_updated",
        actor_id=actor_id,
        target_user_id=target_user_id,
        method="admin_update",
    )


async def deactivate_user(
    db_session: AsyncSession,
    *,
    actor_id: int,
    target_user_id: int,
) -> None:
    user = await UserRepository.get_by_id(
        db_session,
        user_id=target_user_id,
        excluded_roles=frozenset({UserRole.system_admin}),
    )
    if user is None:
        raise user_exceptions.UserNotFoundError()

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


async def reactivate_user(
    db_session: AsyncSession, actor_id: int, target_user_id: int
) -> None:
    user = await UserRepository.get_by_id(
        db_session,
        user_id=target_user_id,
        excluded_roles=frozenset({UserRole.system_admin}),
    )
    if user is None:
        raise user_exceptions.UserNotFoundError()

    if user.is_active:
        logger.warning(
            "user_activation_denied",
            actor_id=actor_id,
            target_user_id=target_user_id,
            denial_reason="user_is_already_active",
        )

        raise user_exceptions.UserAlreadyActiveError()

    user.is_active = True

    await db_session.commit()

    logger.info(
        "user_activated",
        actor_id=actor_id,
        target_user_id=target_user_id,
    )
