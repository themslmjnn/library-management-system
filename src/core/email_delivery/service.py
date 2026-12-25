import asyncio
from collections.abc import Awaitable
from typing import Any

import structlog

from src.core.email_delivery.provider import send_via_mailtrap

logger = structlog.get_logger(__name__)


_background_tasks: set[asyncio.Task[None]] = set()


async def send_email(subject: str, to_email: str, html_body: str) -> None:
    await send_via_mailtrap(subject, to_email, html_body)


async def send_email_safe(email_operation: Awaitable[Any], **log_context: Any) -> None:

    try:
        await email_operation

    except Exception as exc:
        logger.error(
            "background_email_task_failed",
            error=str(exc),
            error_type=type(exc).__name__,
            **log_context,
        )


def send_email_in_background(
    email_operation: Awaitable[Any], **log_context: Any
) -> None:
    task = asyncio.create_task(send_email_safe(email_operation, **log_context))

    _background_tasks.add(task)

    task.add_done_callback(_background_tasks.discard)
