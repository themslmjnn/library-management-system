from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.emails.enums import EmailStatus
from src.emails.models import Email


class EmailRepository:
    @staticmethod
    async def get_pending_batch(
        db_session: AsyncSession, *, limit: int = 10
    ) -> Sequence[Email]:
        stmt = (
            select(Email)
            .where(
                Email.status == EmailStatus.PENDING,
                Email.scheduled_for <= func.now(),
            )
            .order_by(Email.id.asc())
            .limit(limit)
        )

        result = await db_session.execute(stmt)

        return result.scalars().all()
