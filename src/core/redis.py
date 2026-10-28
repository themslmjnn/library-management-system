import json
from typing import Any

from fastapi import FastAPI, Request
from redis.asyncio import Redis

from src.core.logging import get_logger

logger = get_logger(__name__)


async def init_redis(app: FastAPI) -> None:
    settings = app.state.settings

    client = Redis.from_url(settings.REDIS_URL, decode_responses=True)

    try:
        await client.ping()

    except BaseException:
        await client.aclose()

        raise

    app.state.redis = client

    logger.info(
        "redis_connected",
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        db=settings.REDIS_DB,
    )


async def close_redis(app: FastAPI) -> None:
    if hasattr(app.state, "redis"):
        await app.state.redis.aclose()

        logger.info("redis_closed")


def get_redis(request: Request) -> Redis:
    return request.app.state.redis  # type: ignore[no-any-return]


async def get_cache(redis: Redis, key: str) -> Any | None:
    try:
        value = await redis.get(key)

    except Exception as exc:
        logger.warning(
            "redis_get_cache_failed",
            key=key,
            error=str(exc),
        )

        return None

    if value is None:
        return None

    try:
        return json.loads(value)

    except ValueError:
        logger.warning("redis_cache_value_invalid", key=key)

        return None


async def set_cache(redis: Redis, key: str, value: Any, ttl_seconds: int = 300) -> None:
    try:
        await redis.set(key, json.dumps(value), ex=ttl_seconds)

    except Exception as exc:
        logger.warning(
            "redis_set_cache_failed",
            key=key,
            error=str(exc),
        )


async def delete_cache(redis: Redis, *keys: str) -> None:
    if not keys:
        return

    try:
        await redis.delete(*keys)

    except Exception as exc:
        logger.warning(
            "redis_delete_cache_failed",
            keys=list(keys),
            error=str(exc),
        )
