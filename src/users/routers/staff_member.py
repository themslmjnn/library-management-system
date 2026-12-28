from typing import Annotated

from fastapi import APIRouter, Query, status

from src.core.dependencies import DBSessionDep, IntIdPathDep, PaginationDep, SettingsDep
from src.core.pagination.schemas import PaginatedResponse
from src.core.security.authorization import StaffMemberDep
from src.core.utils.enums import OrderBy
from src.users import schemas as user_schemas
from src.users.services import staff_member as staff_user_service
from src.users.utils.enums import UserSortField

router = APIRouter(tags=["Users Module - Staff Members"])


@router.post(
    "/staff/users",
    response_model=user_schemas.UserResponseDetailed,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    db_session: DBSessionDep,
    authenticated_user: StaffMemberDep,
    payload: user_schemas.CreateUserBase,
    settings: SettingsDep,
):
    return await staff_user_service.create_user(
        db_session,
        actor_id=authenticated_user.id,
        payload=payload,
        settings=settings,
    )


@router.get(
    "/staff/users",
    response_model=PaginatedResponse[user_schemas.UserResponseBase],
    status_code=status.HTTP_200_OK,
)
async def list_users(
    db_session: DBSessionDep,
    authenticated_user: StaffMemberDep,
    pagination: PaginationDep,
    filters: Annotated[user_schemas.UserFilters, Query()],
    sort_by: UserSortField = UserSortField.created_at,
    order: OrderBy = OrderBy.desc,
):
    return await staff_user_service.list_users(
        db_session,
        actor=authenticated_user,
        skip=pagination.skip,
        limit=pagination.limit,
        filters=filters,
        sort_by=sort_by,
        order=order,
    )


@router.get(
    "/staff/users/{user_id}",
    response_model=user_schemas.UserResponseDetailed,
    status_code=status.HTTP_200_OK,
)
async def get_user(
    db_session: DBSessionDep,
    authenticated_user: StaffMemberDep,
    user_id: IntIdPathDep,
):
    return await staff_user_service.get_user(
        db_session,
        actor=authenticated_user,
        target_user_id=user_id,
    )


@router.patch(
    "/staff/users/{user_id}/deactivate",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def deactivate_user(
    db_session: DBSessionDep,
    authenticated_user: StaffMemberDep,
    user_id: IntIdPathDep,
):
    await staff_user_service.deactivate_user(
        db_session,
        actor=authenticated_user,
        target_user_id=user_id,
    )


@router.patch(
    "/staff/users/{user_id}/reactivate",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def reactivate_user(
    db_session: DBSessionDep,
    authenticated_user: StaffMemberDep,
    user_id: IntIdPathDep,
):
    await staff_user_service.reactivate_user(
        db_session,
        actor=authenticated_user,
        target_user_id=user_id,
    )
