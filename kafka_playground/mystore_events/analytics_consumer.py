"""
A SECOND consumer group reading the SAME topic: fan-out.

    python -m kafka_playground.mystore_events.analytics_consumer

Run it together with notification_consumer. Both receive every purchase, each with its own
offsets. This is the thing Redis Streams needs consumer groups + extra setup for, and Pub/Sub
cannot do at all (no replay: a subscriber that was offline misses the message forever).

Try: produce 50 events first, THEN start this consumer for the first time -> it replays
all of them (new group + auto_offset_reset="earliest").
"""

import asyncio
import logging
from collections import defaultdict

from aiokafka import AIOKafkaConsumer

from kafka_playground import config
from kafka_playground.mystore_events.events import PurchaseCompleted

logger = logging.getLogger("analytics-consumer")


async def main() -> None:
    consumer = AIOKafkaConsumer(
        config.TOPIC_PURCHASES,
        bootstrap_servers=config.BOOTSTRAP_SERVERS,
        group_id=config.GROUP_ANALYTICS,
        auto_offset_reset="earliest",
        enable_auto_commit=True,  # analytics counters tolerate small replays
    )
    revenue: dict[str, float] = defaultdict(float)
    units: dict[str, int] = defaultdict(int)

    await consumer.start()
    try:
        async for msg in consumer:
            try:
                event = PurchaseCompleted.from_bytes(msg.value)
            except ValueError:
                logger.warning("skipping malformed message at offset %s", msg.offset)
                continue
            revenue[event.product_name] += event.total_price
            units[event.product_name] += event.amount
            logger.info(
                "p%s@%s %-9s -> units=%s revenue=%.2f",
                msg.partition, msg.offset, event.product_name,
                units[event.product_name], revenue[event.product_name],
            )
    finally:
        await consumer.stop()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
