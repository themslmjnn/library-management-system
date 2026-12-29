from collections.abc import Sequence

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.pagination.utils import paginate
from src.core.utils.enums import OrderBy
from src.users.enums import UserRole, UserSortField
from src.users.models import User
from src.users.schemas import UserFilters


class UserRepository:
    @staticmethod
    def apply_filters(base_query: Select[User], filters: UserFilters) -> Select[User]:
        if filters.username:
            base_query = base_query.where(
                User.username.icontains(filters.username, autoescape=True)
            )
        if filters.first_name:
            base_query = base_query.where(
                User.first_name.icontains(filters.first_name, autoescape=True)
            )
        if filters.last_name:
            base_query = base_query.where(
                User.last_name.icontains(filters.last_name, autoescape=True)
            )
        if filters.email:
            base_query = base_query.where(
                User.email.icontains(filters.email, autoescape=True)
            )
        if filters.phone_number:
            base_query = base_query.where(
                User.phone_number.icontains(filters.phone_number, autoescape=True)
            )
        if filters.role:
            base_query = base_query.where(User.role == filters.role)
        if filters.is_active:
            base_query = base_query.where(User.is_active == filters.is_active)

        return base_query

    @staticmethod
    def apply_sorting(
        base_query: Select[User],
        sort_by: UserSortField,
        order: OrderBy,
    ) -> Select[User]:
        if sort_by not in UserSortField:
            sort_by = UserSortField.created_at

        sort_column = getattr(User, sort_by)

        if order == OrderBy.desc:
            return base_query.order_by(sort_column.desc(), User.id.desc())

        return base_query.order_by(sort_column.asc(), User.id.asc())

    @staticmethod
    async def list_users(
        db_session: AsyncSession,
        *,
        excluded_roles: frozenset[UserRole] | None = None,
        allowed_roles: frozenset[UserRole] | None = None,
        skip: int = 0,
        limit: int = 10,
        filters: UserFilters,
        sort_by: UserSortField = UserSortField.created_at,
        order: OrderBy = OrderBy.desc,
    ) -> tuple[Sequence[User], int]:
        stmt = select(User).where(User.role != UserRole.system_admin)

        if excluded_roles is not None:
            stmt = stmt.where(User.role.not_in(excluded_roles))
        if allowed_roles is not None:
            stmt = stmt.where(User.role.in_(allowed_roles))

        stmt = UserRepository.apply_filters(stmt, filters)
        stmt = UserRepository.apply_sorting(stmt, sort_by, order)

        return await paginate(db_session, stmt, skip, limit)

    @staticmethod
    async def get_by_id(
        db_session: AsyncSession,
        *,
        user_id: int,
        excluded_roles: frozenset[UserRole] | None = None,
        allowed_roles: frozenset[UserRole] | None = None,
    ) -> User | None:
        stmt = select(User).where(User.id == user_id)

        if excluded_roles is not None:
            stmt = stmt.where(User.role.not_in(excluded_roles))
        if allowed_roles is not None:
            stmt = stmt.where(User.role.in_(allowed_roles))

        result = await db_session.execute(stmt)

        return result.scalar_one_or_none()
