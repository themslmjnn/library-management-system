import structlog
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.email_delivery.service import send_email_in_background
from core.email_delivery.templates.account_created import (
    send_account_created_notification,
)
from emails.utils.enums import EmailType
from src.core.config import Settings
from src.core.security.helpers import hash_password
from src.core.utils.helpers import get_integrity_error_constraint_name
from src.users import schemas as user_schemas
from src.users.models.user import User
from src.users.utils import exceptions as user_exceptions
from users.repository import UserRepository
from utils.enums import UserRole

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
