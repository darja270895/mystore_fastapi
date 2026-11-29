"""In-memory implementations of the login service ports (no DB, no crypto cost)."""

from __future__ import annotations

from backend.login_service.login_ports import DuplicateAccountError
from backend.login_service.login_schemas import AccountRecord


class FakeAccountRepository:
    def __init__(self) -> None:
        self.accounts: dict[int, AccountRecord] = {}
        self.add_calls = 0
        self.fail_ping = False
        self.raise_duplicate_on_add = False

    async def get_by_email(self, email: str) -> AccountRecord | None:
        return next((a for a in self.accounts.values() if a.email == email), None)

    async def get_by_id(self, account_id: int) -> AccountRecord | None:
        return self.accounts.get(account_id)

    async def add(self, email: str, name: str, password_hash: str) -> AccountRecord:
        self.add_calls += 1
        if self.raise_duplicate_on_add or await self.get_by_email(email):
            raise DuplicateAccountError(email)
        record = AccountRecord(
            id=len(self.accounts) + 1,
            email=email,
            name=name,
            password_hash=password_hash,
        )
        self.accounts[record.id] = record
        return record

    async def ping(self) -> None:
        if self.fail_ping:
            raise ConnectionError("database down")


class FakePasswordHasher:
    """Reversible and instant — only for tests."""

    def hash(self, password: str) -> str:
        return f"hashed:{password}"

    def verify(self, password: str, password_hash: str | None) -> bool:
        return password_hash == f"hashed:{password}"
