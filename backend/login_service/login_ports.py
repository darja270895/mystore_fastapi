"""
Application ports of the login microservice.

The service (core) depends only on these Protocols. Concrete technology lives in adapters:
  AccountRepository -> login_db_interface.LoginDbInterface (SQLAlchemy)
  PasswordHasher    -> login_adapters.ScryptPasswordHasher
  TokenIssuer       -> login_adapters.JwtTokenIssuer
"""

from __future__ import annotations

from typing import Protocol

from backend.login_service.login_schemas import AccountRecord, IssuedToken, TokenClaims


class DuplicateAccountError(Exception):
    """An account with this e-mail already exists."""


class InvalidTokenError(Exception):
    """Token is malformed, tampered with, expired or issued by someone else."""


class AccountRepository(Protocol):
    """Driven port: persistence of login accounts."""

    async def get_by_email(self, email: str) -> AccountRecord | None: ...

    async def get_by_id(self, account_id: int) -> AccountRecord | None: ...

    async def add(self, email: str, name: str, password_hash: str) -> AccountRecord:
        """Persist a new account. Raises DuplicateAccountError if the e-mail is taken."""
        ...

    async def ping(self) -> None:
        """Raise if the backing store is unreachable (used by the readiness probe)."""
        ...


class PasswordHasher(Protocol):
    """Driven port: one-way password hashing. Both calls are CPU-bound."""

    def hash(self, password: str) -> str: ...

    def verify(self, password: str, password_hash: str | None) -> bool:
        """
        Check a password. `password_hash=None` (unknown account) must still spend the
        same time as a real check and return False, so response time does not leak
        which e-mails are registered.
        """
        ...


class TokenIssuer(Protocol):
    """Driven port: creation and verification of access tokens."""

    def issue(self, account: AccountRecord) -> IssuedToken: ...

    def decode(self, token: str) -> TokenClaims:
        """Return verified claims or raise InvalidTokenError."""
        ...
