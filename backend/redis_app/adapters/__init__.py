from dataclasses import dataclass

import redis.asyncio as asyncredis

from backend.redis_app.adapters.card import (
    RedisCardEventPublisher,
    RedisCardEventStream,
    RedisCardStore,
    RedisEventCompletion,
)
from backend.redis_app.adapters.product_cache import RedisProductCache
from backend.redis_app.adapters.purchase import (
    RedisConsumerLeadership,
    RedisPurchaseCoordinator,
    RedisPurchaseEventSource,
    RedisPurchaseEvents,
    RedisRecentPurchaseFeed,
)
from backend.redis_app.redis_service import (
    RedisCacheService,
    RedisHashService,
    RedisLockService,
    RedisPipelineService,
    RedisPublishService,
    RedisRateLimiter,
    RedisStreamService,
    RedisZSetService,
)


@dataclass(frozen=True)
class RedisAdapters:
    product_cache: RedisProductCache
    purchase_coordinator: RedisPurchaseCoordinator
    purchase_events: RedisPurchaseEvents
    recent_purchases: RedisRecentPurchaseFeed
    card_store: RedisCardStore
    card_publisher: RedisCardEventPublisher
    card_event_stream: RedisCardEventStream
    event_completion: RedisEventCompletion
    purchase_event_source: RedisPurchaseEventSource
    consumer_leadership: RedisConsumerLeadership


def build_redis_adapters(client: asyncredis.Redis) -> RedisAdapters:
    cache = RedisCacheService(client)
    locks = RedisLockService(client)
    rates = RedisRateLimiter(client)
    streams = RedisStreamService(client)
    publisher = RedisPublishService(client)
    hashes = RedisHashService(client)
    zsets = RedisZSetService(client)
    pipelines = RedisPipelineService(client)

    return RedisAdapters(
        product_cache=RedisProductCache(cache),
        purchase_coordinator=RedisPurchaseCoordinator(rates, locks),
        purchase_events=RedisPurchaseEvents(pipelines),
        recent_purchases=RedisRecentPurchaseFeed(zsets),
        card_store=RedisCardStore(hashes, cache),
        card_publisher=RedisCardEventPublisher(publisher),
        card_event_stream=RedisCardEventStream(client),
        event_completion=RedisEventCompletion(cache),
        purchase_event_source=RedisPurchaseEventSource(streams),
        consumer_leadership=RedisConsumerLeadership(locks),
    )


__all__ = ["RedisAdapters", "build_redis_adapters"]
