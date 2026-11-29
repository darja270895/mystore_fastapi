"""Playground settings. Deliberately independent from backend.config."""

import os

BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

# Topic naming: <domain>.<entity>.<event>.<version>
TOPIC_HELLO = "hello"
TOPIC_PURCHASES = "mystore.purchases.completed.v1"
TOPIC_PURCHASES_DLQ = "mystore.purchases.completed.v1.dlq"
TOPIC_ACCOUNTS = "mystore.accounts.registered.v1"  # used in docs/ideas, not yet in code

# Consumer groups: one group == one "logical service".
GROUP_NOTIFICATIONS = "notification-service"
GROUP_ANALYTICS = "analytics-service"
