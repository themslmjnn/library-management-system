from fastapi import APIRouter, status

from src.core.dependencies import DBSessionDep, SettingsDep
from src.core.security.authorization import SystemAdminDep
from src.users.schemas.system_admin import CreateUserAdmin, UserResponseAdminDetailed
from src.users.services import system_admin as admin_user_service

router = APIRouter(tags=["Users Module - System Admin"])


@router.post(
    "/admin/users",
    response_model=UserResponseAdminDetailed,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    db_session: DBSessionDep,
    authenticated_user: SystemAdminDep,
    payload: CreateUserAdmin,
    settings: SettingsDep,
):
    return await admin_user_service.create_user(
        db_session,
        actor_id=authenticated_user.id,
        payload=payload,
        settings=settings,
    )
