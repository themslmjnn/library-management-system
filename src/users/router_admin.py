from typing import Annotated

from fastapi import APIRouter, Depends, Path, Request, status

from src.core.dependencies import (
    db_session_dependency,
    pagination_dependency,
    redis_dependency,
    require_system_admin,
    require_system_and_library_admin,
)
from src.pagination import PaginatedResponse
from src.users.models import User
from src.users.schemas import (
    CreateUserAdmin,
    SearchUserAdmin,
    UpdateUser,
    UserResponseAdminDetailed,
    UserResponseBase,
)
from src.users.service import UserServiceAdmin
from src.utils.enums import OrderBy, UserSortField

router = APIRouter(
    prefix="/admin/users",
    tags=["Users - System Admin"],
)


@router.post(
    "",
    response_model=UserResponseAdminDetailed,
    status_code=status.HTTP_201_CREATED,
)
async def register_user(
    db_session: db_session_dependency,
    current_user: Annotated[User, Depends(require_system_admin)],
    payload: CreateUserAdmin,
):
    return await UserServiceAdmin.create_account(db_session, current_user.id, payload)


@router.get(
    "",
    response_model=PaginatedResponse[UserResponseBase],
    status_code=status.HTTP_200_OK,
)
async def get_users(
    db_session: db_session_dependency,
    _current_user: Annotated[User, Depends(require_system_admin)],
    pagination: pagination_dependency,
    filters: Annotated[SearchUserAdmin, Depends()],
    sort_by: str = UserSortField.created_at,
    order: str = OrderBy.desc,
):
    return await UserServiceAdmin.get_users(
        db_session, pagination.skip, pagination.limit, filters, sort_by, order
    )


@router.get(
    "/{user_id}",
    response_model=UserResponseAdminDetailed,
    status_code=status.HTTP_200_OK,
)
async def get_user_by_id(
    db_session: db_session_dependency,
    redis: redis_dependency,
    _current_user: Annotated[User, Depends(require_system_admin)],
    user_id: Annotated[int, Path(ge=1)],
):
    return await UserServiceAdmin.get_user_by_id(db_session, redis, user_id)


@router.patch("/{user_id}/deactivation", status_code=status.HTTP_204_NO_CONTENT)
async def deactivate_user(
    db_session: db_session_dependency,
    redis: redis_dependency,
    current_user: Annotated[User, Depends(require_system_admin)],
    user_id: Annotated[int, Path(ge=1)],
):
    return await UserServiceAdmin.deactivate_user(
        db_session, redis, current_user.id, user_id
    )


@router.patch("/{user_id}/activation", status_code=status.HTTP_204_NO_CONTENT)
async def activate_user(
    db_session: db_session_dependency,
    redis: redis_dependency,
    current_user: Annotated[User, Depends(require_system_admin)],
    user_id: Annotated[int, Path(ge=1)],
):
    return await UserServiceAdmin.activate_user(
        db_session, redis, current_user.id, user_id
    )


@router.patch(
    "/{user_id}", response_model=UserResponseAdmin, status_code=status.HTTP_200_OK
)
async def update_user(
    db: async_db_dependency,
    current_user: Annotated[User, Depends(require_system_admin)],
    user_id: Annotated[int, Path(ge=1)],
    update_request: UpdateUser,
):
    return await UserServiceAdmin.update_user(
        db, current_user.id, user_id, update_request
    )


@router.patch(
    "/{user_id}/email",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def update_user_email(
    db: async_db_dependency,
    current_user: Annotated[User, Depends(require_system_admin)],
    user_id: Annotated[int, Path(ge=1)],
    update_request: UpdateUserEmail,
):
    await UserServiceAdmin.update_user_email(
        db, current_user.id, user_id, update_request
    )


@router.post("/{user_id}/password", status_code=status.HTTP_204_NO_CONTENT)
@user_limiter.limit("5/minute")
async def create_reset_password_request(
    request: Request,
    db: async_db_dependency,
    current_user: Annotated[User, Depends(require_system_and_library_admin)],
    user_id: Annotated[int, Path(ge=1)],
):
    await UserServiceAdmin.create_reset_password_request(db, current_user, user_id)
