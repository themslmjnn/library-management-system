from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import Settings, get_settings
from src.database.connection import async_session_factory
from src.utils.enums import BookCategory, BookSortField, OrderBy


# DATABASE
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as db_session:
        yield db_session


DBSessionDep = Annotated[AsyncSession, Depends(get_db_session)]


# SETTINGS
SettingsDep = Annotated[Settings, Depends(get_settings)]


# PAGINATION
class PaginationParams(BaseModel):
    skip: int = Query(ge=0, default=0)
    limit: int = Query(ge=1, le=100, default=10)


pagination_dependency = Annotated[PaginationParams, Depends(PaginationParams)]


class BookQueryParams(PaginationParams):
    title: str | None = Query(default=None)
    author: str | None = Query(default=None)
    category: BookCategory | None = Query(default=None)
    sort_by: BookSortField = Query(default=BookSortField.created_at)
    order: OrderBy = Query(default=OrderBy.desc)
