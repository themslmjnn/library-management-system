from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import OAuth2PasswordBearer

from src.auth.repositories.session import SessionRepository
from src.core.dependencies import DBSessionDep
from src.core.security.helpers import decode_access_token
from src.users.repositories.user import UserRepository
from src.utils.enums import UserRole
from src.utils.exceptions import AccountInactiveError, InvalidAccessTokenError

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


@dataclass
class CurrentUser:
    user_id: int
    role: UserRole


async def authenticate_user(
    request: Request,
    db_session: DBSessionDep,
    access_token: str = Depends(oauth2_scheme),
) -> CurrentUser:
    try:
        payload = decode_access_token(
            access_token=access_token, settings=request.app.state.settings
        )

        user_id = int(payload.get("sub"))
        role = UserRole(payload["role"])
        access_token_version = int(payload.get("version"))

    except ValueError, TypeError, KeyError:
        raise InvalidAccessTokenError()

    user = await UserRepository.get_by_id(db_session, user_id)
    if user is None:
        raise InvalidAccessTokenError()

    session = await SessionRepository.get_by_user_id(db_session, user_id)

    if session.access_token_version != access_token_version:
        raise InvalidAccessTokenError()

    if not user.is_active:
        raise AccountInactiveError()

    return CurrentUser(user_id=user_id, role=role)


AuthenticatedUserDep = Annotated[CurrentUser, Depends(authenticate_user)]
