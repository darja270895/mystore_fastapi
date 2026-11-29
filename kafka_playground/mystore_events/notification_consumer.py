"""
Kafka replacement idea for backend/redis_app/stream_consumer.py (PurchaseStreamConsumer).

    python -m kafka_playground.mystore_events.notification_consumer
    python -m kafka_playground.mystore_events.notification_consumer --poison-purchase-id 3   # DLQ demo

What this fixes compared with the Redis Stream consumer:
  * No leader lock: run N copies, Kafka splits partitions between them (consumer group).
  * Offsets live in Kafka, not in a local `last_id = "$"` variable -> restart does not skip events.
  * A failing message is retried, then parked in a dead-letter topic instead of being dropped.
  * Processing is idempotent, because Kafka delivers AT LEAST ONCE.

Delivery order used here (the important lesson):
    process -> (retry / DLQ) -> commit offset        i.e. commit AFTER the side effect.
Crash between "process" and "commit" => the message is redelivered => idempotency absorbs it.
"""

from __future__ import annotations

import argparse
import asyncio
import logging

from aiokafka import AIOKafkaConsumer, AIOKafkaProducer, TopicPartition

from kafka_playground import config
from kafka_playground.mystore_events.events import PurchaseCompleted

logger = logging.getLogger("notification-consumer")

MAX_ATTEMPTS = 3
BACKOFF_SECONDS = 0.5


class InMemoryNotificationStore:
    """
    Stand-in for the `notifications` table.

    Real version: INSERT ... ON CONFLICT DO NOTHING with a UNIQUE constraint on
    (kind, purchase_id) -- your Notification model has no such column yet (see the plan doc).
    """

    def __init__(self) -> None:
        self._seen_event_ids: set[str] = set()
        self.rows: list[dict] = []

    async def save_once(self, event: PurchaseCompleted) -> bool:
        if event.event_id in self._seen_event_ids:
            return False  # duplicate delivery: do nothing
        self._seen_event_ids.add(event.event_id)
        self.rows.append(
            {"user_id": event.user_id, "kind": "purchase_confirmed", "payload": event.model_dump_json()}
        )
        return True


async def process(event: PurchaseCompleted, store: InMemoryNotificationStore, poison_id: int | None) -> None:
    if poison_id is not None and event.purchase_id == poison_id:
        raise RuntimeError(f"simulated permanent failure for purchase {event.purchase_id}")
    created = await store.save_once(event)
    logger.info(
        "%s notification user=%s purchase=%s",
        "saved " if created else "skipped duplicate",
        event.user_id,
        event.purchase_id,
    )


async def send_to_dlq(dlq: AIOKafkaProducer, msg, error: Exception) -> None:
    await dlq.send_and_wait(
        config.TOPIC_PURCHASES_DLQ,
        value=msg.value,
        key=msg.key,
        headers=[
            ("error", repr(error).encode()),
            ("orig_topic", msg.topic.encode()),
            ("orig_partition", str(msg.partition).encode()),
            ("orig_offset", str(msg.offset).encode()),
        ],
    )
    logger.error("parked in DLQ: %s[%s]@%s (%r)", msg.topic, msg.partition, msg.offset, error)


async def handle_message(msg, store, dlq, poison_id) -> None:
    """Never raises for a bad MESSAGE; only raises when Kafka itself is unreachable."""
    try:
        event = PurchaseCompleted.from_bytes(msg.value)
    except ValueError as exc:  # pydantic.ValidationError is a ValueError: poison pill
        await send_to_dlq(dlq, msg, exc)  # retrying a malformed payload can never succeed
        return

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            await process(event, store, poison_id)
            return
        except Exception as exc:  # noqa: BLE001 - any business failure is retried
            logger.warning("attempt %s/%s failed: %r", attempt, MAX_ATTEMPTS, exc)
            if attempt == MAX_ATTEMPTS:
                await send_to_dlq(dlq, msg, exc)
                return
            await asyncio.sleep(BACKOFF_SECONDS * 2 ** (attempt - 1))


async def main(poison_id: int | None) -> None:
    consumer = AIOKafkaConsumer(
        config.TOPIC_PURCHASES,
        bootstrap_servers=config.BOOTSTRAP_SERVERS,
        group_id=config.GROUP_NOTIFICATIONS,
        enable_auto_commit=False,      # WE decide when a message counts as done
        auto_offset_reset="earliest",  # a brand-new group starts from the beginning of the log
    )
    dlq = AIOKafkaProducer(bootstrap_servers=config.BOOTSTRAP_SERVERS, acks="all")
    store = InMemoryNotificationStore()

    await consumer.start()
    await dlq.start()
    logger.info("consuming %s as group %s", config.TOPIC_PURCHASES, config.GROUP_NOTIFICATIONS)
    try:
        async for msg in consumer:
            await handle_message(msg, store, dlq, poison_id)
            # Commit offset+1 = "next message I want". Per message is simple but slow;
            # production code usually commits every N messages or every few seconds.
            await consumer.commit({TopicPartition(msg.topic, msg.partition): msg.offset + 1})
    finally:
        await dlq.stop()
        await consumer.stop()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    parser = argparse.ArgumentParser()
    parser.add_argument("--poison-purchase-id", type=int, default=None)
    args = parser.parse_args()
    try:
        asyncio.run(main(args.poison_purchase_id))
    except KeyboardInterrupt:
        pass
