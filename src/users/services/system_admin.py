import structlog
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.repositories.session import SessionRepository
from src.core.config import Settings
from src.core.email_delivery.service import send_email_in_background
from src.core.email_delivery.templates.admin_user_credentials_override import (
    build_admin_credentials_override_email,
)
from src.core.email_delivery.templates.admin_user_identity_override import (
    send_admin_user_identity_override_email,
)
from src.core.pagination.schemas import PaginatedResponse
from src.core.pagination.utils import calculate_has_more
from src.core.utils.enums import OrderBy
from src.core.utils.helpers import get_integrity_error_constraint_name
from src.emails.enums import EmailType
from src.emails.models import Email
from src.users import exceptions as user_exceptions
from src.users import schemas as user_schemas
from src.users.enums import UserRole, UserSortField
from src.users.models import User
from src.users.repository import UserRepository
from src.users.services.shared import (
    apply_updates,
    create_inactive_user,
    raise_for_unique_violation,
)

logger = structlog.get_logger(__name__)


async def create_user(
    db_session: AsyncSession,
    *,
    actor_id: int,
    payload: user_schemas.CreateUserAdmin,
    settings: Settings,
) -> User:
    try:
        new_user = await create_inactive_user(
            db_session,
            actor_id=actor_id,
            payload=payload,
            role=payload.role,
            settings=settings,
        )

    except IntegrityError as exc:
        await db_session.rollback()

        constraint_name = get_integrity_error_constraint_name(exc)

        logger.warning(
            "user_creation_failed",
            actor_id=actor_id,
            failure_reason="integrity_error",
            constraint_name=constraint_name,
        )

        raise_for_unique_violation(constraint_name)

        raise

    logger.info(
        "user_created",
        actor_id=actor_id,
        new_user_id=new_user.id,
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
        db_session,
        user_id=user_id,
        excluded_roles=frozenset({UserRole.system_admin}),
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
    settings: Settings,
) -> None:
    user = await UserRepository.get_by_id(
        db_session,
        user_id=target_user_id,
        excluded_roles=frozenset({UserRole.system_admin}),
    )
    if user is None:
        raise user_exceptions.UserNotFoundError()

    try:
        if not apply_updates(user, payload):
            return

        user_email = user.email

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

    send_email_in_background(
        send_admin_user_identity_override_email(user_email, settings),
        email_type=EmailType.ADMIN_IDENTITY_OVERRIDE,
    )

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
    settings: Settings,
) -> None:
    user = await UserRepository.get_by_id(
        db_session,
        user_id=target_user_id,
        excluded_roles=frozenset({UserRole.system_admin}),
    )
    if user is None:
        raise user_exceptions.UserNotFoundError()

    user_old_email = user.email

    updates = payload.model_dump(exclude_unset=True)

    if not updates:
        return

    old_values = {field: getattr(user, field) for field in updates}

    try:
        if not apply_updates(user, payload):
            return

        changed_values = {
            field: (old_values[field], getattr(user, field)) for field in updates
        }

        subject, html_body = build_admin_credentials_override_email(
            changed_values, settings
        )

        db_session.add(
            Email(
                recipient_email=user_old_email,
                subject=subject,
                html_body=html_body,
                email_type=EmailType.ADMIN_CREDENTIALS_OVERRIDE,
                triggered_by=actor_id,
            )
        )

        await db_session.commit()

    except IntegrityError as exc:
        await db_session.rollback()

        constraint_name = get_integrity_error_constraint_name(exc)

        logger.warning(
            "updating_user_credentials_failed",
            actor_id=actor_id,
            target_user_id=target_user_id,
            failure_reason="integrity_error",
            constraint_name=constraint_name,
        )

        raise_for_unique_violation(constraint_name)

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
