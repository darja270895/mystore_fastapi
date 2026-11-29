"""
Hour 2 toy producer.

    python -m kafka_playground.hello.producer

Experiment: change the keys. Same key -> same partition (ordering per key).
Use key=None and watch messages spread across partitions.
"""

import asyncio

from aiokafka import AIOKafkaProducer

from kafka_playground import config


async def main() -> None:
    producer = AIOKafkaProducer(bootstrap_servers=config.BOOTSTRAP_SERVERS)
    await producer.start()  # fetches cluster metadata; fails fast if the broker is down
    try:
        for i in range(10):
            key = f"user-{i % 3}".encode()
            value = f"message {i}".encode()
            meta = await producer.send_and_wait(config.TOPIC_HELLO, value=value, key=key)
            print(f"sent {value!r:16} key={key.decode():7} -> partition={meta.partition} offset={meta.offset}")
    finally:
        await producer.stop()  # flushes pending batches


if __name__ == "__main__":
    asyncio.run(main())
