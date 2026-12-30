import structlog
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.repositories.session import SessionRepository
from src.core.config import Settings
from src.core.pagination.schemas import PaginatedResponse
from src.core.pagination.utils import calculate_has_more
from src.core.security.authentication import CurrentUser
from src.core.utils.enums import OrderBy
from src.core.utils.helpers import get_integrity_error_constraint_name
from src.users import exceptions as user_exceptions
from src.users import schemas as user_schemas
from src.users.enums import UserRole, UserSortField
from src.users.helpers import raise_for_unique_violation
from src.users.models import User
from src.users.repository import UserRepository
from src.users.services.shared import create_inactive_user

logger = structlog.get_logger(__name__)


async def create_user(
    db_session: AsyncSession,
    *,
    actor_id: int,
    payload: user_schemas.CreateUserBase,
    settings: Settings,
) -> User:
    try:
        new_user = await create_inactive_user(
            db_session,
            actor_id=actor_id,
            payload=payload,
            role=UserRole.guest,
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
    actor: CurrentUser,
    skip: int,
    limit: int,
    filters: user_schemas.UserFilters,
    sort_by: UserSortField,
    order: OrderBy,
) -> PaginatedResponse[User]:
    if actor.role == UserRole.library_admin:
        allowed_roles = frozenset(
            {UserRole.receptionist, UserRole.member, UserRole.guest}
        )
    elif actor.role == UserRole.receptionist:
        allowed_roles = frozenset({UserRole.member, UserRole.guest})

    users, total = await UserRepository.list_users(
        db_session,
        allowed_roles=allowed_roles,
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
    db_session: AsyncSession, actor: CurrentUser, user_id: int
) -> user_schemas.UserResponseDetailed:
    if actor.role == UserRole.library_admin:
        allowed_roles = frozenset(
            {UserRole.receptionist, UserRole.member, UserRole.guest}
        )
    elif actor.role == UserRole.receptionist:
        allowed_roles = frozenset({UserRole.member, UserRole.guest})

    user = await UserRepository.get_by_id(
        db_session,
        user_id,
        allowed_roles=allowed_roles,
    )
    if user is None:
        raise user_exceptions.UserNotFoundError()

    return user


async def deactivate_user(
    db_session: AsyncSession,
    *,
    actor: CurrentUser,
    target_user_id: int,
) -> None:
    if actor.role == UserRole.library_admin:
        allowed_roles = frozenset(
            {UserRole.receptionist, UserRole.member, UserRole.guest}
        )
    elif actor.role == UserRole.receptionist:
        allowed_roles = frozenset({UserRole.member, UserRole.guest})

    user = await UserRepository.get_by_id(
        db_session,
        user_id=target_user_id,
        allowed_roles=allowed_roles,
    )
    if user is None:
        raise user_exceptions.UserNotFoundError()

    if not user.is_active:
        logger.warning(
            "user_deactivation_denied",
            actor_id=actor.id,
            target_user_id=target_user_id,
            denial_reason="user_is_already_inactive",
        )

        raise user_exceptions.UserAlreadyInactiveError()

    user.is_active = False

    await SessionRepository.increment_access_token_version(db_session, target_user_id)

    await db_session.commit()

    logger.info(
        "user_deactivated",
        actor_id=actor.id,
        target_user_id=target_user_id,
    )


async def reactivate_user(
    db_session: AsyncSession, *, actor: CurrentUser, target_user_id: int
) -> None:
    if actor.role == UserRole.library_admin:
        allowed_roles = frozenset(
            {UserRole.receptionist, UserRole.member, UserRole.guest}
        )
    elif actor.role == UserRole.receptionist:
        allowed_roles = frozenset({UserRole.member, UserRole.guest})

    user = await UserRepository.get_by_id(
        db_session,
        user_id=target_user_id,
        allowed_roles=allowed_roles,
    )
    if user is None:
        raise user_exceptions.UserNotFoundError()

    if user.is_active:
        logger.warning(
            "user_activation_denied",
            actor_id=actor.id,
            target_user_id=target_user_id,
            denial_reason="user_is_already_active",
        )

        raise user_exceptions.UserAlreadyActiveError()

    user.is_active = True

    await db_session.commit()

    logger.info(
        "user_activated",
        actor_id=actor.id,
        target_user_id=target_user_id,
    )
