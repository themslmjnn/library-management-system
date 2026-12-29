from typing import Annotated

from fastapi import Depends

from src.core.exceptions.exceptions import AccessDeniedError
from src.core.security.authentication import AuthenticatedUserDep, CurrentUser
from src.users.enums import UserRole


def require_roles(*roles: UserRole):
    def guard(authenticated_user: AuthenticatedUserDep) -> CurrentUser:
        if authenticated_user.role not in roles:
            raise AccessDeniedError()

        return authenticated_user

    return guard


SystemAdminDep = Annotated[CurrentUser, Depends(require_roles(UserRole.system_admin))]
StaffMemberDep = Annotated[
    CurrentUser, Depends(require_roles(UserRole.library_admin, UserRole.receptionist))
]
