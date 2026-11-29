"""
Kafka version of the `PurchaseEvents` port (backend/purchases/purchase_ports.py).

The port is just:   async def dispatch(self, event) -> None
so `KafkaPurchaseEvents` could later be injected into PurchaseService exactly where
`RedisPurchaseEvents` is today. NOT wired anywhere yet.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from aiokafka import AIOKafkaProducer

from kafka_playground import config
from kafka_playground.mystore_events.events import PurchaseCompleted

logger = logging.getLogger(__name__)


class KafkaPurchaseEvents:
    def __init__(self, producer: AIOKafkaProducer, topic: str = config.TOPIC_PURCHASES):
        self._producer = producer
        self._topic = topic

    async def dispatch(self, event) -> None:
        """Accepts the backend PurchaseEvent (or anything with model_dump) or our own model."""
        if not isinstance(event, PurchaseCompleted):
            event = PurchaseCompleted(**event.model_dump())

        # send_and_wait: returns only after the broker acknowledged (acks="all").
        # Raises on failure -> the caller decides (see outbox_sketch.py for the robust way).
        meta = await self._producer.send_and_wait(
            self._topic,
            value=event.to_bytes(),
            key=event.partition_key,
            headers=[("event_type", event.event_type.encode())],
        )
        logger.info(
            "purchase %s -> %s[%s]@%s", event.purchase_id, meta.topic, meta.partition, meta.offset
        )


@asynccontextmanager
async def kafka_producer():
    """Create ONE producer per process (like your Redis pool) and reuse it for all requests."""
    producer = AIOKafkaProducer(
        bootstrap_servers=config.BOOTSTRAP_SERVERS,
        acks="all",               # wait for all in-sync replicas: no silent loss
        enable_idempotence=True,  # retries cannot create duplicates inside the broker log
        linger_ms=5,              # tiny batching window: better throughput, +5 ms latency
    )
    await producer.start()
    try:
        yield producer
    finally:
        await producer.stop()
