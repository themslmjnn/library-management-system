from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.models.session import UserSession


class SessionRepository:
    @staticmethod
    async def get_by_user_id(
        db_session: AsyncSession, user_id: int
    ) -> UserSession | None:
        stmt = select(UserSession).where(UserSession.user_id == user_id)

        result = await db_session.execute(stmt)

        return result.scalar_one_or_none()

    @staticmethod
    async def increment_access_token_version(
        db_session: AsyncSession, user_id: int
    ) -> None:
        stmt = (
            update(UserSession)
            .where(UserSession.user_id == user_id)
            .values(access_token_version=UserSession.access_token_version + 1)
        )

        await db_session.execute(stmt)
