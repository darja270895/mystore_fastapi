"""
Fake order traffic so you can watch consumers without touching the real app.

    python -m kafka_playground.mystore_events.simulate_purchases --count 20 --interval 0.2
"""

import argparse
import asyncio
import logging
import random

from kafka_playground.mystore_events.events import PurchaseCompleted
from kafka_playground.mystore_events.producer import KafkaPurchaseEvents, kafka_producer

PRODUCTS = {1: ("Mouse", 10.0), 2: ("Keyboard", 25.5), 3: ("Monitor", 199.0)}


async def main(count: int, interval: float) -> None:
    async with kafka_producer() as producer:
        events = KafkaPurchaseEvents(producer)
        for purchase_id in range(1, count + 1):
            product_id = random.choice(list(PRODUCTS))
            name, price = PRODUCTS[product_id]
            amount = random.randint(1, 3)
            await events.dispatch(
                PurchaseCompleted(
                    purchase_id=purchase_id,
                    user_id=random.randint(1, 5),
                    product_id=product_id,
                    amount=amount,
                    product_name=name,
                    total_price=price * amount,
                )
            )
            await asyncio.sleep(interval)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--interval", type=float, default=0.2)
    args = parser.parse_args()
    asyncio.run(main(args.count, args.interval))
