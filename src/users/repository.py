from collections.abc import Sequence

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.core.pagination.utils import paginate
from src.users.models.user import User
from src.users.schemas import UserFilters
from src.utils.enums import OrderBy, UserRole, UserSortField


class UserRepositoryBase:
    @staticmethod
    async def get_user_by_email(
        db_session: AsyncSession,
        email: str,
    ) -> User | None:
        result = await db_session.execute(select(User).filter(User.email == email))

        return result.scalar_one_or_none()

    @staticmethod
    async def get_user_by_username_and_phone_number_with_session(
        db_session: AsyncSession,
        username: str,
        phone_number: str,
    ) -> User | None:
        result = await db_session.execute(
            select(User)
            .options(joinedload(User.session))
            .filter(
                User.username == username,
                User.phone_number == phone_number,
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    def apply_base_filters(
        base_query: Select, filters: SearchUserBase | SearchUserAdmin
    ) -> Select:
        if filters is None:
            return base_query

        if filters.first_name:
            base_query = base_query.filter(
                User.first_name.ilike(f"%{filters.first_name}%")
            )

        if filters.last_name:
            base_query = base_query.filter(
                User.last_name.ilike(f"%{filters.last_name}%")
            )

        if filters.email:
            base_query = base_query.filter(User.email.ilike(f"%{filters.email}%"))

        if isinstance(filters, SearchUserAdmin):
            if filters.username:
                base_query = base_query.filter(
                    User.username.ilike(f"%{filters.username}%")
                )

            if filters.phone_number:
                base_query = base_query.filter(
                    User.phone_number.ilike(f"%{filters.phone_number}%")
                )

            if filters.role:
                base_query = base_query.filter(User.role == filters.role)

            if filters.is_active is not None:
                base_query = base_query.filter(User.is_active == filters.is_active)

        return base_query

    @staticmethod
    def apply_sorting(base_query: Select, sort_by: str, order: str) -> Select:
        if sort_by not in UserSortField:
            sort_by = UserSortField.created_at

        sort_column = getattr(User, sort_by)

        if order == OrderBy.desc:
            return base_query.order_by(sort_column.desc())

        return base_query.order_by(sort_column.asc())

    @staticmethod
    async def paginate(
        db_session: AsyncSession,
        query: Select,
        skip: int,
        limit: int,
    ) -> tuple[list[User], int]:

        count_result = await db_session.execute(
            select(func.count()).select_from(query.subquery())
        )

        total = count_result.scalar_one()

        result = await db_session.execute(query.offset(skip).limit(limit))

        return result.scalars().all(), total

    @staticmethod
    async def get_users(
        db_session: AsyncSession,
        *,
        excluded_roles: frozenset[UserRole] | None = None,
        allowed_roles: frozenset[UserRole] | None = None,
        filters: SearchUserBase | SearchUserAdmin,
        sort_by: str = UserSortField.created_at,
        order: str = OrderBy.desc,
        skip: int = 0,
        limit: int = 10,
    ) -> tuple[list[User], int]:
        query = select(User)

        if excluded_roles:
            query = query.filter(User.role.not_in(excluded_roles))
        if allowed_roles:
            query = query.filter(User.role.in_(allowed_roles))

        query = UserRepositoryBase.apply_base_filters(query, filters)
        query = UserRepositoryBase.apply_sorting(query, sort_by, order)

        return await UserRepositoryBase.paginate(db_session, query, skip, limit)

    @staticmethod
    async def get_user_by_id(
        db_session: AsyncSession,
        user_id: int,
        *,
        load_auth: bool = False,
        load_activation: bool = False,
        allowed_roles: frozenset[UserRole] | None = None,
        excluded_roles: frozenset[UserRole] | None = None,
    ) -> User | None:
        query = select(User).filter(User.id == user_id)

        if allowed_roles:
            query = query.filter(User.role.in_(allowed_roles))
        if excluded_roles:
            query = query.filter(User.role.not_in(excluded_roles))
        if load_auth:
            query = query.options(joinedload(User.user_auth))
        if load_activation:
            query = query.options(joinedload(User.activation))

        result = await db_session.execute(query)

        return result.scalar_one_or_none()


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
            base_query = base_query.where(
                User.role.icontains(filters.role, autoescape=True)
            )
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
        stmt = select(User).where(User.role != UserRole.SYSTEM_ADMIN)

        if excluded_roles is not None:
            stmt = stmt.where(User.role.not_in(excluded_roles))
        if allowed_roles is not None:
            stmt = stmt.where(User.role.in_(allowed_roles))

        stmt = UserRepository.apply_filters(stmt, filters)
        stmt = UserRepository.apply_sorting(stmt, sort_by, order)

        return await paginate(db_session, stmt, skip, limit)

    @staticmethod
    async def get_by_id(db_session: AsyncSession, user_id: int) -> User | None:
        stmt = select(User).where(User.id == user_id)

        result = await db_session.execute(stmt)

        return result.scalar_one_or_none()
