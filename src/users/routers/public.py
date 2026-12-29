from fastapi import APIRouter, status

from src.core.dependencies import DBSessionDep, SettingsDep
from src.core.security.authentication import AuthenticatedUserDep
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
    settings: SettingsDep,
):
    return await user_service.create_account(db_session, payload, settings)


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


@router.patch(
    "/users/me/identity",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def update_my_identity(
    db_session: DBSessionDep,
    authenticated_user: AuthenticatedUserDep,
    payload: user_schemas.UpdateUserIdentityAdmin,
):
    await user_service.update_my_identity(
        db_session,
        user_id=authenticated_user.user_id,
        payload=payload,
    )


@router.patch(
    "/users/me/credentials",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def update_my_credentials(
    db_session: DBSessionDep,
    authenticated_user: AuthenticatedUserDep,
    payload: user_schemas.UpdateUserCredentialsAdmin,
):
    await user_service.update_my_credentials(
        db_session,
        user_id=authenticated_user.user_id,
        payload=payload,
    )


@router.patch(
    "/users/me/password",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def update_my_password(
    db_session: DBSessionDep,
    authenticated_user: AuthenticatedUserDep,
    payload: user_schemas.UpdateMyPassword,
):
    await user_service.update_my_password(
        db_session,
        user_id=authenticated_user.user_id,
        payload=payload,
    )
