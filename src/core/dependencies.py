from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, Path, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.core.config import Settings, get_settings
from src.core.pagination.schemas import PaginationParams
from src.utils.enums import BookCategory, BookSortField, OrderBy


# DATABASE
async def get_db_session(request: Request) -> AsyncIterator[AsyncSession]:
    session_factory: async_sessionmaker[AsyncSession] = (
        request.app.state.session_factory
    )

    async with session_factory() as db_session:
        yield db_session


DBSessionDep = Annotated[AsyncSession, Depends(get_db_session)]


# SETTINGS
SettingsDep = Annotated[Settings, Depends(get_settings)]


# PAGINATION
PaginationDep = Annotated[PaginationParams, Query()]

# PATH PARAMETERS
IntIdPathDep = Annotated[int, Path(ge=1, le=2147483647)]


class BookQueryParams(PaginationParams):
    title: str | None = Query(default=None)
    author: str | None = Query(default=None)
    category: BookCategory | None = Query(default=None)
    sort_by: BookSortField = Query(default=BookSortField.created_at)
    order: OrderBy = Query(default=OrderBy.desc)
