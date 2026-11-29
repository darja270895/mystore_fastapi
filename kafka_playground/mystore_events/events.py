"""
Event contract for the purchase topic.

This is a COPY-by-design of backend.purchases.purchase_events.PurchaseEvent plus the
metadata Kafka consumers need (event_id for idempotency, schema_version for evolution).
It does not import anything from `backend`, so the playground stays disconnected.
"""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from pydantic import BaseModel, Field


class PurchaseCompleted(BaseModel):
    # --- envelope -----------------------------------------------------------
    event_id: str = Field(default_factory=lambda: uuid4().hex)  # idempotency key for consumers
    event_type: str = "purchase.completed"
    schema_version: int = 1  # bump on breaking changes; only ADD optional fields otherwise

    # --- payload (same fields as backend PurchaseEvent) ---------------------
    purchase_id: int
    user_id: int
    product_id: int
    amount: int
    product_name: str
    total_price: float
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # Partition key. Same key -> same partition -> strict order for that key.
    # user_id: all events of one user are ordered (good for notifications).
    # product_id would instead order all stock changes of one product.
    @property
    def partition_key(self) -> bytes:
        return str(self.user_id).encode()

    def to_bytes(self) -> bytes:
        return self.model_dump_json().encode()

    @classmethod
    def from_bytes(cls, raw: bytes) -> "PurchaseCompleted":
        return cls.model_validate_json(raw)
