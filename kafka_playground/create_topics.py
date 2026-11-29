"""
Create topics explicitly (production never relies on auto-creation).

    python -m kafka_playground.create_topics

Partitions = max parallelism of ONE consumer group. 3 here, so up to 3 consumers
in the same group can share the work. You can add partitions later, never remove.
Replication factor must be 1 on a single-broker dev cluster.
"""

import asyncio

from aiokafka.admin import AIOKafkaAdminClient, NewTopic
from aiokafka.errors import TopicAlreadyExistsError

from kafka_playground import config

TOPICS = [
    NewTopic(config.TOPIC_HELLO, num_partitions=3, replication_factor=1),
    NewTopic(config.TOPIC_PURCHASES, num_partitions=3, replication_factor=1),
    # DLQ rarely needs parallelism: 1 partition keeps failed messages in order.
    NewTopic(config.TOPIC_PURCHASES_DLQ, num_partitions=1, replication_factor=1),
]


async def main() -> None:
    admin = AIOKafkaAdminClient(bootstrap_servers=config.BOOTSTRAP_SERVERS)
    await admin.start()
    try:
        for topic in TOPICS:
            try:
                await admin.create_topics([topic])
                print(f"created  {topic.name} (partitions={topic.num_partitions})")
            except TopicAlreadyExistsError:
                print(f"exists   {topic.name}")
        print("all topics:", sorted(await admin.list_topics()))
    finally:
        await admin.close()


if __name__ == "__main__":
    asyncio.run(main())
