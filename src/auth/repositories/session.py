from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.models.session import UserSession


class SessionRepository:
    @staticmethod
    async def get_by_user_id(
        db_session: AsyncSession, user_id: int
    ) -> UserSession | None:
        stmt = select(UserSession).where(UserSession.user_id == user_id)

        result = await db_session.execute(stmt)

        return result.scalar_one_or_none()
