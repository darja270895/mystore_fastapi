"""
Transactional Outbox, as a self-contained demo (in-memory SQLite, no backend imports).

    python -m kafka_playground.outbox_sketch

THE PROBLEM in backend/purchases/purchase_service.py create_purchase():

    await self.db_session.commit()          # 1. purchase is saved
    await self._emit_async_side_effects()   # 2. event is sent  <- crash/network error HERE
                                            #    => purchase exists, nobody is ever told.
                                            #    (today a Redis error here even returns 500
                                            #     to the user for an order that DID succeed)

You cannot make "DB commit" and "Kafka send" one atomic action (two different systems).

THE FIX: write the event into an `outbox` table INSIDE THE SAME DB TRANSACTION as the purchase.
A separate relay process reads unpublished rows and sends them to Kafka, then marks them sent.
  * Crash before commit        -> neither purchase nor event exist. Consistent.
  * Crash after commit         -> event is in the outbox; the relay sends it later.
  * Crash after send, before   -> relay sends it AGAIN. Consumers must be idempotent
    "mark published"              (event_id) -- at-least-once, never lost.

In your project the equivalent is an `OutboxEvent` model + Alembic migration, an insert next to
`create_stock_movement(...)` before the commit, and the relay as a background task or CronJob.
"""

import asyncio
import json
import sqlite3
from uuid import uuid4

from aiokafka import AIOKafkaProducer

from kafka_playground import config

SCHEMA = """
CREATE TABLE purchases (
    id INTEGER PRIMARY KEY, user_id INTEGER, product_id INTEGER, amount INTEGER
);
CREATE TABLE outbox (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id TEXT NOT NULL UNIQUE,
    topic TEXT NOT NULL,
    msg_key TEXT NOT NULL,
    payload TEXT NOT NULL,
    published_at TEXT            -- NULL = still waiting for the relay
);
"""


def create_purchase_with_outbox(db: sqlite3.Connection, user_id: int, product_id: int, amount: int) -> int:
    """Business row + event row commit together or not at all."""
    with db:  # sqlite3 connection as context manager = one transaction (commit / rollback)
        cur = db.execute(
            "INSERT INTO purchases (user_id, product_id, amount) VALUES (?, ?, ?)",
            (user_id, product_id, amount),
        )
        purchase_id = cur.lastrowid
        event_id = uuid4().hex
        db.execute(
            "INSERT INTO outbox (event_id, topic, msg_key, payload) VALUES (?, ?, ?, ?)",
            (
                event_id,
                config.TOPIC_PURCHASES,
                str(user_id),
                json.dumps(
                    {
                        "event_id": event_id,
                        "purchase_id": purchase_id,
                        "user_id": user_id,
                        "product_id": product_id,
                        "amount": amount,
                        "product_name": f"product-{product_id}",
                        "total_price": 10.0 * amount,
                    }
                ),
            ),
        )
    return purchase_id


async def relay_once(db: sqlite3.Connection, producer: AIOKafkaProducer, batch_size: int = 100) -> int:
    """Publish pending outbox rows in insertion order. Returns how many were sent."""
    rows = db.execute(
        "SELECT id, topic, msg_key, payload FROM outbox WHERE published_at IS NULL ORDER BY id LIMIT ?",
        (batch_size,),
    ).fetchall()
    for row_id, topic, key, payload in rows:
        await producer.send_and_wait(topic, value=payload.encode(), key=key.encode())
        with db:
            db.execute("UPDATE outbox SET published_at = datetime('now') WHERE id = ?", (row_id,))
    # With several relay instances use `SELECT ... FOR UPDATE SKIP LOCKED` (PostgreSQL) or a
    # single relay; SQLite has no row locks, so this demo assumes exactly one relay.
    return len(rows)


async def demo() -> None:
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)

    for user_id in (1, 2, 3):
        create_purchase_with_outbox(db, user_id=user_id, product_id=1, amount=2)
    pending = db.execute("SELECT COUNT(*) FROM outbox WHERE published_at IS NULL").fetchone()[0]
    print(f"pending in outbox before relay: {pending}")

    producer = AIOKafkaProducer(
        bootstrap_servers=config.BOOTSTRAP_SERVERS, acks="all", enable_idempotence=True
    )
    await producer.start()
    try:
        sent = await relay_once(db, producer)
    finally:
        await producer.stop()
    print(f"relay sent {sent} events to {config.TOPIC_PURCHASES}")


if __name__ == "__main__":
    asyncio.run(demo())
