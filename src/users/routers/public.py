from fastapi import APIRouter, status

from core.security.authentication import AuthenticatedUserDep
from src.core.dependencies import DBSessionDep
from src.users import schemas as user_schemas
from src.users.services import public as user_service

router = APIRouter(tags=["Users Module - Public Endpoints"])


@router.post(
    "/users",
    response_model=user_schemas.UserResponseMeDetailed,
    status_code=status.HTTP_201_CREATED,
)
async def create_account(
    db_session: DBSessionDep,
    payload: user_schemas.CreateUserPublic,
):
    return await user_service.create_account(db_session, payload=payload)


@router.get(
    "/users/me",
    response_model=user_schemas.UserResponseMeDetailed,
    status_code=status.HTTP_200_OK,
)
async def get_my_profile(
    db_session: DBSessionDep,
    authenticated_user: AuthenticatedUserDep,
):
    return await user_service.get_my_profile(
        db_session, user_id=authenticated_user.user_id
    )
