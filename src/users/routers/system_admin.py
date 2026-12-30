from typing import Annotated

from fastapi import APIRouter, Query, status

from src.core.dependencies import DBSessionDep, IntIdPathDep, PaginationDep, SettingsDep
from src.core.pagination.schemas import PaginatedResponse
from src.core.security.authorization import SystemAdminDep
from src.core.utils.enums import OrderBy
from src.users import schemas as user_schemas
from src.users.enums import UserSortField
from src.users.services import system_admin as admin_user_service

router = APIRouter(tags=["Users Module - System Admin"])


@router.post(
    "/admin/users",
    response_model=user_schemas.UserResponseDetailed,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    db_session: DBSessionDep,
    authenticated_user: SystemAdminDep,
    payload: user_schemas.CreateUserAdmin,
    settings: SettingsDep,
):
    return await admin_user_service.create_user(
        db_session,
        actor_id=authenticated_user.user_id,
        payload=payload,
        settings=settings,
    )


@router.get(
    "/admin/users",
    response_model=PaginatedResponse[user_schemas.UserResponseBase],
    status_code=status.HTTP_200_OK,
)
async def list_users(
    db_session: DBSessionDep,
    _authenticated_user: SystemAdminDep,
    pagination: PaginationDep,
    filters: Annotated[user_schemas.UserFilters, Query()],
    sort_by: UserSortField = UserSortField.created_at,
    order: OrderBy = OrderBy.desc,
):
    return await admin_user_service.list_users(
        db_session,
        skip=pagination.skip,
        limit=pagination.limit,
        filters=filters,
        sort_by=sort_by,
        order=order,
    )


@router.get(
    "/admin/users/{user_id}",
    response_model=user_schemas.UserResponseDetailed,
    status_code=status.HTTP_200_OK,
)
async def get_user(
    db_session: DBSessionDep,
    _authenticated_user: SystemAdminDep,
    user_id: IntIdPathDep,
):
    return await admin_user_service.get_user(db_session, user_id)


@router.patch(
    "/admin/users/{user_id}/identity",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def update_user_identity(
    db_session: DBSessionDep,
    authenticated_user: SystemAdminDep,
    user_id: IntIdPathDep,
    payload: user_schemas.UpdateUserIdentityAdmin,
):
    await admin_user_service.update_user_identity(
        db_session,
        actor_id=authenticated_user.user_id,
        target_user_id=user_id,
        payload=payload,
    )


@router.patch(
    "/admin/users/{user_id}/credentials",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def update_user_credentials(
    db_session: DBSessionDep,
    authenticated_user: SystemAdminDep,
    user_id: IntIdPathDep,
    payload: user_schemas.UpdateUserCredentialsAdmin,
    settings: SettingsDep,
):
    await admin_user_service.update_user_credentials(
        db_session,
        actor_id=18,
        target_user_id=user_id,
        payload=payload,
        settings=settings,
    )


@router.patch(
    "/admin/users/{user_id}/deactivate",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def deactivate_user(
    db_session: DBSessionDep,
    authenticated_user: SystemAdminDep,
    user_id: IntIdPathDep,
):
    await admin_user_service.deactivate_user(
        db_session,
        actor_id=authenticated_user.user_id,
        target_user_id=user_id,
    )


@router.patch(
    "/admin/users/{user_id}/reactivate",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def reactivate_user(
    db_session: DBSessionDep,
    authenticated_user: SystemAdminDep,
    user_id: IntIdPathDep,
):
    await admin_user_service.reactivate_user(
        db_session,
        actor_id=authenticated_user.user_id,
        target_user_id=user_id,
    )
