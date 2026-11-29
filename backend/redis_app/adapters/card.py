from collections.abc import AsyncIterator

import redis.asyncio as asyncredis
import asyncio
from backend.card.card_events import CardEvent
from backend.card.card_schemas import CardItem, CardResponse
from backend.config import settings
from backend.redis_app import keys
from backend.redis_app.redis_service import (
    RedisCacheService,
    RedisHashService,
    RedisPublishService,
)


class RedisCardStore:
    def __init__(self, hashes: RedisHashService, cache: RedisCacheService):
        self._hashes = hashes
        self._cache = cache

    async def get(self, user_id: int) -> CardResponse:
        card_key = keys.card_key(user_id)
        raw = await self._hashes.hgetall(card_key)
        names = await self._hashes.hgetall(f"{card_key}:names")
        items = [
            CardItem(
                product_id=int(product_id),
                product_name=names.get(product_id),
                amount=int(amount),
            )
            for product_id, amount in raw.items()
        ]
        items.sort(key=lambda item: item.product_id)
        return CardResponse(
            user_id=user_id,
            items=items,
            total_items=sum(item.amount for item in items),
        )

    async def apply_add(self, event: CardEvent) -> int:
        if event.product_id is None:
            return 0
        card_key = keys.card_key(event.user_id)
        amount = await self._hashes.hincrby(
            card_key,
            str(event.product_id),
            event.amount,
        )
        if event.product_name:
            await self._hashes.hset(
                f"{card_key}:names",
                str(event.product_id),
                event.product_name,
            )
        return amount

    async def apply_remove(self, event: CardEvent) -> None:
        if event.product_id is None:
            return
        card_key = keys.card_key(event.user_id)
        field = str(event.product_id)
        await self._hashes.hdel(card_key, field)
        await self._hashes.hdel(f"{card_key}:names", field)

    async def clear(self, user_id: int) -> None:
        card_key = keys.card_key(user_id)
        await self._cache.delete_value(card_key)
        await self._cache.delete_value(f"{card_key}:names")


class RedisCardEventPublisher:
    def __init__(self, publisher: RedisPublishService):
        self._publisher = publisher

    async def publish(self, event: CardEvent) -> str:
        await self._publisher.publish(
            settings.CARD_CHANNEL,
            event.model_dump(mode="json"),
        )
        return settings.CARD_CHANNEL


class RedisEventCompletion:
    _MARKER_TTL_SECONDS = 120

    def __init__(self, cache: RedisCacheService):
        self._cache = cache

    async def try_claim(self, event_id: str) -> bool:
        return await self._cache.set_nx(
            keys.card_event_claim_key(event_id),
            "1",
            ex=self._MARKER_TTL_SECONDS,
        )

    async def mark_applied(self, event_id: str) -> None:
        await self._cache.set_nx(
            keys.card_event_applied_key(event_id),
            "1",
            ex=self._MARKER_TTL_SECONDS,
        )

    async def wait_applied(self, event_id: str, timeout_s: float = 2.0) -> None:
        marker = keys.card_event_applied_key(event_id)
        deadline = asyncio.get_running_loop().time() + timeout_s
        while asyncio.get_running_loop().time() < deadline:
            if await self._cache.exists(marker):
                return
            await asyncio.sleep(0.02)
        raise TimeoutError(f"Card event {event_id} was not applied in time")

    async def release_claim(self, event_id: str) -> None:
        await self._cache.delete_value(keys.card_event_claim_key(event_id))


class RedisCardEventStream:
    """One dedicated Pub/Sub connection for each SSE consumer."""

    def __init__(self, client: asyncredis.Redis):
        self._client = client

    async def messages(self) -> AsyncIterator[str | None]:
        pubsub = self._client.pubsub()
        await pubsub.subscribe(settings.CARD_CHANNEL)
        try:
            while True:
                message = await pubsub.get_message(
                    ignore_subscribe_messages=True,
                    timeout=1.0,
                )
                if message is None:
                    yield None
                    continue
                if message.get("type") == "message":
                    data = message["data"]
                    yield data.decode() if isinstance(data, bytes) else str(data)
        finally:
            await pubsub.unsubscribe(settings.CARD_CHANNEL)
            await pubsub.aclose()
