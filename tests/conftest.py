from collections.abc import AsyncIterator, Iterator
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from redis.asyncio import Redis
from sqlalchemy import NullPool, create_engine
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from src.auth.schemas import CreateAccessTokenRequest
from src.core.config import settings
from src.core.dependencies import get_db_session
from src.core.redis import close_redis, init_redis
from src.core.security import create_access_token
from src.database import Base
from src.main import app
from src.users.models import User, UserRole
from src.users.repository import UserRepositoryBase
from src.users.schemas import CreateUserAdmin, CreateUserBase, CreateUserPublic
from tests.constants import NEW_PASSWORD
from tests.factories import (
    make_library_admin,
    make_member,
    make_receptionist,
    make_system_admin,
    make_user,
)

SYNC_DB_URL = URL.create(
    "postgresql+psycopg2",
    username=settings.DB_USER,
    password=settings.DB_PASSWORD,
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database=settings.DB_NAME,
)

test_engine = create_async_engine(
    settings.DATABASE_URL,
    poolclass=NullPool,
)


@pytest.fixture(scope="session", autouse=True)
def _guard_test_environment() -> None:
    problems: list[str] = []

    if settings.ENVIRONMENT != "test":
        problems.append(f"ENVIRONMENT is '{settings.ENVIRONMENT}', expected 'test'")

    if settings.REDIS_DB != 1:
        problems.append(f"REDIS_DB is {settings.REDIS_DB}, expected 1 for tests")

    if problems:
        pytest.exit(
            "Refusing to run tests: " + "; ".join(problems),
            returncode=2,
        )


@pytest.fixture(scope="session")
def create_tables(_guard_test_environment: None) -> Iterator[None]:
    sync_engine = create_engine(SYNC_DB_URL)

    try:
        Base.metadata.create_all(sync_engine)

        yield

    finally:
        Base.metadata.drop_all(sync_engine)

        sync_engine.dispose()


@pytest_asyncio.fixture
async def db_test_session(create_tables: None) -> AsyncIterator[AsyncSession]:
    async with test_engine.connect() as conn:
        outer = await conn.begin()

        session = AsyncSession(
            bind=conn,
            expire_on_commit=False,
            autoflush=False,
            join_transaction_mode="create_savepoint",
        )

        async def override_get_db_session() -> AsyncIterator[AsyncSession]:
            yield session

        app.dependency_overrides[get_db_session] = override_get_db_session

        try:
            yield session

        finally:
            app.dependency_overrides.pop(get_db_session, None)

            await session.close()
            await outer.rollback()


@pytest_asyncio.fixture
async def redis_client() -> AsyncIterator[Redis]:
    app.state.settings = settings

    await init_redis(app)

    client: Redis = app.state.redis

    try:
        await client.flushdb()

        yield client

    finally:
        await close_redis(app)

        del app.state.redis


@pytest_asyncio.fixture
async def client(
    db_test_session: AsyncSession, redis_client: Redis
) -> AsyncIterator[AsyncClient]:
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as async_client:
        yield async_client


@pytest.fixture
def mock_response():
    return MagicMock()


async def make_auth_header(test_db: AsyncSession, user: User) -> dict:
    user_session = await UserRepositoryBase.get_user_by_id(
        test_db, user.id, load_session=True
    )

    token = create_access_token(
        CreateAccessTokenRequest(
            user_id=user.id,
            role=user.role,
            access_token_version=user_session.session.access_token_version,
        )
    )

    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def system_admin(test_db):
    return await make_system_admin(test_db)


@pytest_asyncio.fixture
async def library_admin(test_db):
    return await make_library_admin(test_db)


@pytest_asyncio.fixture
async def receptionist(test_db):
    return await make_receptionist(test_db)


@pytest_asyncio.fixture
async def member(test_db):
    return await make_member(test_db)


@pytest_asyncio.fixture
async def guest(test_db):
    return await make_user(test_db, role=UserRole.guest)


create_user_request = {
    "username": "test_username",
    "first_name": "Test",
    "last_name": "User",
    "email": "test_email@gmail.com",
    "phone_number": "+15550000001",
    "date_of_birth": "1990-01-01",
}


@pytest.fixture
def valid_create_user_request_admin(role: UserRole = UserRole.guest):
    return CreateUserAdmin(
        **create_user_request,
        role=role,
    )


@pytest.fixture
def valid_create_user_request_staff():
    return CreateUserBase(
        **create_user_request,
    )


@pytest.fixture
def valid_create_user_request_public():
    return CreateUserPublic(
        **create_user_request,
        password=NEW_PASSWORD,
    )


@pytest.fixture
def mock_send_forgot_password_email(mocker):
    return mocker.patch(
        "src.auth.service.send_forgot_password_email",
        new_callable=AsyncMock,
    )


@pytest.fixture
def mock_send_email_change_verification(mocker):
    return mocker.patch(
        "src.users.service.email_sender.send_email_change_verification",
        new_callable=AsyncMock,
    )


@pytest.fixture
def mock_send_password_changed_confirmation(mocker):
    return mocker.patch(
        "src.users.service.email_sender.send_password_changed_confirmation",
        new_callable=AsyncMock,
    )


@pytest.fixture
def mock_send_already_registered_email(mocker):
    return mocker.patch(
        "src.users.service.email_sender.send_already_registered_email",
        new_callable=AsyncMock,
    )


@pytest.fixture
def mock_send_admin_email_override_notification(mocker):
    return mocker.patch(
        "src.users.service.email_sender.send_admin_email_override_notification",
        new_callable=AsyncMock,
    )


@pytest.fixture
def mock_send_account_deactivation_email(mocker):
    return mocker.patch(
        "src.users.service.email_sender.send_account_deactivation_email",
        new_callable=AsyncMock,
    )


@pytest.fixture
def mock_send_account_activation_email(mocker):
    return mocker.patch(
        "src.users.service.email_sender.send_account_activation_email",
        new_callable=AsyncMock,
    )


@pytest.fixture
def mock_delete_cache_users(mocker):
    return mocker.patch("src.users.service.delete_cache")


@pytest.fixture
def mock_set_cache_users(mocker):
    return mocker.patch("src.users.service.set_cache")
