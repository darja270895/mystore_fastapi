import json

from redis.client import Pipeline

from backend.config import settings
from backend.purchases.purchase_events import PurchaseEvent
from backend.redis_app import keys
from backend.redis_app.redis_service import (
    RedisCacheService,
    RedisLockService,
    RedisPublishService,
    RedisRateLimiter,
    RedisStreamService,
    RedisZSetService, RedisPipelineService,
)


class RedisPurchaseCoordinator:
    def __init__(self, rates: RedisRateLimiter, locks: RedisLockService):
        self._rates = rates
        self._locks = locks

    async def check_rate_limit(self, user_id: int) -> tuple[bool, int]:
        return await self._rates.check_rate_limit(
            key=keys.buy_rate_limit_key(user_id),
            limit=settings.RATE_LIMIT_BUY_PER_MINUTE,
            window_seconds=60,
        )

    async def acquire_stock_lock(self, product_id: int, token: str) -> bool:
        return await self._locks.acquire_lock(
            key=keys.stock_lock_key(product_id),
            token=token,
            ttl_ms=settings.STOCK_LOCK_TTL_MS,
        )

    async def release_stock_lock(self, product_id: int, token: str) -> None:
        await self._locks.release_lock(keys.stock_lock_key(product_id), token)


class RedisPurchaseEvents:
    def __init__(
            self,
            # cache: RedisCacheService,
            # streams: RedisStreamService,
            # publisher: RedisPublishService,
            # zsets: RedisZSetService,
            pipelines=RedisPipelineService

    ):
        # self._cache = cache
        # self._streams = streams
        # self._publisher = publisher
        # self._zsets = zsets
        self._pipelines = pipelines

    async def dispatch(self, event: PurchaseEvent) -> None:
        """One RTT (MULTI/EXEC). """

        payload = event.model_dump(mode="json")
        payload_json = event.model_dump_json()

        fields = {key: json.dumps(value) if isinstance(value, (dict, list)) else str(value)
                  for key, value in payload.items()}
        operations = [("delete", keys.product_cache_key((event.product_id))),
                      ("xadd", settings.PURCHASE_STREAM, fields),
                      ("publish", settings.PURCHASE_CHANNEL, payload_json),
                      ("zadd", settings.RECENT_PURCHASES_ZSET, {event.model_dump_json(): event.created_at.timestamp()}),
                      ("zremrangebyrank", settings.RECENT_PURCHASES_ZSET, 0, -(settings.RECENT_PURCHASES_MAX + 1))]

        await self._pipelines.universal_pipeline_execute(operations, transaction=True)

        # def queue (pipeline: Pipeline):
        #     pipeline.delete(keys.product_cache_key(event.product_id))
        #     pipeline

        # await self._cache.delete_value(keys.product_cache_key(event.product_id))
        # fields = {
        #     key: str(value)
        #     for key, value in event.model_dump(mode="json").items()
        # }
        # await self._streams.stream_add(settings.PURCHASE_STREAM, fields)
        # await self._publisher.publish(
        #     settings.PURCHASE_CHANNEL,
        #     event.model_dump(mode="json"),
        # )
        # await self._zsets.zadd_scored(
        #     settings.RECENT_PURCHASES_ZSET,
        #     member=event.model_dump_json(),
        #     score=event.created_at.timestamp(),
        # )
        # await self._zsets.zcard_trim(
        #     settings.RECENT_PURCHASES_ZSET,
        #     settings.RECENT_PURCHASES_MAX,
        # )


class RedisRecentPurchaseFeed:
    def __init__(self, zsets: RedisZSetService):
        self._zsets = zsets

    async def list_recent(self, limit: int) -> list[dict]:
        members = await self._zsets.zrevrange(
            settings.RECENT_PURCHASES_ZSET,
            0,
            limit - 1,
        )
        return [json.loads(member) for member in members]


class RedisPurchaseEventSource:
    def __init__(self, streams: RedisStreamService):
        self._streams = streams

    async def read(self, last_id: str) -> list[tuple[str, PurchaseEvent]]:
        messages = await self._streams.stream_read(
            stream=settings.PURCHASE_STREAM,
            last_id=last_id,
            block_ms=2_000,
        )
        return [
            (message_id, PurchaseEvent.model_validate(fields))
            for _stream, entries in messages
            for message_id, fields in entries
        ]


class RedisConsumerLeadership:
    def __init__(self, locks: RedisLockService):
        self._locks = locks

    async def acquire(self, token: str) -> bool:
        return await self._locks.acquire_lock(
            settings.CONSUMER_LEADER_LOCK_KEY,
            token,
            ttl_ms=settings.CONSUMER_LEADER_LOCK_TTL_MS,
        )

    async def refresh(self, token: str) -> bool:
        return await self._locks.refresh_lock(
            settings.CONSUMER_LEADER_LOCK_KEY,
            token,
            ttl_ms=settings.CONSUMER_LEADER_LOCK_TTL_MS,
        )

    async def release(self, token: str) -> None:
        await self._locks.release_lock(settings.CONSUMER_LEADER_LOCK_KEY, token)
