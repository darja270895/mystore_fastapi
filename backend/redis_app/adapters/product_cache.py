from backend.config import settings
from backend.products.product_schemas import ProductResponse
from backend.redis_app import keys
from backend.redis_app.redis_service import RedisCacheService


class RedisProductCache:
    """Redis implementation of the ProductCache application port."""

    def __init__(self, cache: RedisCacheService):
        self._cache = cache

    async def get(self, product_id: int) -> ProductResponse | None:
        value = await self._cache.get_value(keys.product_cache_key(product_id))
        return ProductResponse.model_validate(value) if value is not None else None

    async def put(self, product_id: int, product: ProductResponse) -> None:
        await self._cache.set_value(
            keys.product_cache_key(product_id),
            product.model_dump(mode="json"),
            ex=settings.CACHE_TTL_SECONDS,
        )

    async def invalidate(self, product_id: int) -> None:
        await self._cache.delete_value(keys.product_cache_key(product_id))

    async def ttl(self, product_id: int) -> int:
        return await self._cache.ttl_check(keys.product_cache_key(product_id))
