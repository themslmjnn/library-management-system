import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from src.core.config import Settings, get_settings
from src.core.email_delivery.worker import run_email_worker
from src.core.exceptions.handlers import register_exception_handlers
from src.core.logging import setup_logging
from src.core.middleware import RequestLoggingMiddleware
from src.database.connection import build_db_engine, build_session_factory
from src.users.routers import router as users_module_routers

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    settings: Settings = app.state.settings

    logger.info("application_starting", environment=settings.ENVIRONMENT)

    db_engine: AsyncEngine = build_db_engine(settings)

    email_worker_task: asyncio.Task[None] | None = None

    try:
        async with db_engine.connect() as conn:
            await conn.execute(text("SELECT 1"))

        logger.info("database_connected")

        app.state.db_engine = db_engine
        app.state.session_factory = build_session_factory(db_engine)

        email_worker_task = asyncio.create_task(
            run_email_worker(
                session_factory=app.state.session_factory,
                settings=settings,
            ),
            name="email_worker",
        )

        logger.info("application_ready")

        yield

    finally:
        logger.info("application_shutting_down")

        is_shutdown_completed = True

        if email_worker_task is not None:
            email_worker_task.cancel()

            result = await asyncio.gather(
                email_worker_task,
                return_exceptions=True,
            )

            result = result[0]

            if isinstance(result, BaseException) and not isinstance(
                result, asyncio.CancelledError
            ):
                is_shutdown_completed = False

                logger.error(
                    "worker_shutdown_error",
                    worker=email_worker_task.get_name(),
                    error=str(result),
                    error_type=type(result).__name__,
                )

            logger.info("email_worker_stopped")

        try:
            await db_engine.dispose()

            logger.info("db_engine_disposed")

        except Exception as exc:
            is_shutdown_completed = False

            logger.exception("db_engine_disposal_failed", error=str(exc))

        if is_shutdown_completed:
            logger.info("application_stopped")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    setup_logging()

    app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

    app.state.settings = settings

    # MIDDLEWARES
    app.add_middleware(RequestLoggingMiddleware)

    # EXCEPTIONS
    register_exception_handlers(app)

    # ROUTERS
    app.include_router(users_module_routers)

    return app


app = create_app()
