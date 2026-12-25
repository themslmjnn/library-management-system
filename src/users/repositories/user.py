from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.users.models.user import User


class UserRepository:
    @staticmethod
    async def get_by_id(db_session: AsyncSession, user_id: int) -> User | None:
        stmt = select(User).where(User.id == user_id)

        result = await db_session.execute(stmt)

        return result.scalar_one_or_none()
