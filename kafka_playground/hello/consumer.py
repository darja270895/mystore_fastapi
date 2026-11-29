"""
Hour 2 toy consumer.

    python -m kafka_playground.hello.consumer [group_id]

Experiments:
  1. Run it, then run the producer. You see all messages.
  2. Stop and start it again with the SAME group  -> it resumes (committed offsets).
  3. Start it with a NEW group id                  -> it replays from the beginning.
  4. Start two consumers in the SAME group         -> partitions are split between them.
"""

import asyncio
import sys

from aiokafka import AIOKafkaConsumer

from kafka_playground import config


async def main(group_id: str) -> None:
    consumer = AIOKafkaConsumer(
        config.TOPIC_HELLO,
        bootstrap_servers=config.BOOTSTRAP_SERVERS,
        group_id=group_id,
        auto_offset_reset="earliest",  # what to do when the group has NO committed offset yet
        enable_auto_commit=True,       # fine for a toy; the real consumers commit manually
    )
    await consumer.start()
    print(f"[{group_id}] waiting for messages, Ctrl+C to stop")
    try:
        async for msg in consumer:
            print(
                f"[{group_id}] partition={msg.partition} offset={msg.offset} "
                f"key={msg.key.decode() if msg.key else None} value={msg.value.decode()}"
            )
    finally:
        await consumer.stop()  # leaves the group cleanly -> fast rebalance for the others


if __name__ == "__main__":
    try:
        asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "hello-group"))
    except KeyboardInterrupt:
        pass
