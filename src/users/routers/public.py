from fastapi import APIRouter, status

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
