from fastapi import APIRouter, status

from core.dependencies import DBSessionDep, SettingsDep
from core.security.authorization import StaffMemberDep
from src.users import schemas as user_schemas
from src.users.services import staff_member as staff_user_service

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
