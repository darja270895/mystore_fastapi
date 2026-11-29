"""
Infrastructure adapters for the login service ports: password hashing and JWT tokens.

Password hashing uses scrypt from the standard library (memory-hard, no extra dependency).
Tokens are HS256 JWTs signed with LOGIN_JWT_SECRET (PyJWT).
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from backend.login_service.login_ports import InvalidTokenError
from backend.login_service.login_schemas import AccountRecord, IssuedToken, TokenClaims


def _b64e(raw: bytes) -> str:
    return base64.b64encode(raw).decode("ascii")


class ScryptPasswordHasher:
    """Stored format: scrypt$<n>$<r>$<p>$<salt_b64>$<hash_b64> (parameters travel with the hash)."""

    _SCHEME = "scrypt"
    _SALT_BYTES = 16
    _KEY_BYTES = 32

    def __init__(self, n: int = 2**14, r: int = 8, p: int = 1):
        self._n, self._r, self._p = n, r, p
        # Verified against when the account does not exist, so the timing stays comparable.
        self._dummy_hash = self.hash(secrets.token_urlsafe(16))

    def _derive(self, password: str, salt: bytes, n: int, r: int, p: int) -> bytes:
        return hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=n,
            r=r,
            p=p,
            dklen=self._KEY_BYTES,
            maxmem=128 * n * r * 2,
        )

    def hash(self, password: str) -> str:
        salt = os.urandom(self._SALT_BYTES)
        digest = self._derive(password, salt, self._n, self._r, self._p)
        return f"{self._SCHEME}${self._n}${self._r}${self._p}${_b64e(salt)}${_b64e(digest)}"

    def verify(self, password: str, password_hash: str | None) -> bool:
        if password_hash is None:
            self.verify(password, self._dummy_hash)
            return False
        try:
            scheme, n, r, p, salt_b64, digest_b64 = password_hash.split("$")
            if scheme != self._SCHEME:
                return False
            expected = base64.b64decode(digest_b64)
            actual = self._derive(password, base64.b64decode(salt_b64), int(n), int(r), int(p))
        except (ValueError, TypeError):
            return False
        return hmac.compare_digest(actual, expected)


class JwtTokenIssuer:
    def __init__(self, secret: str, algorithm: str, issuer: str, ttl_seconds: int):
        self._secret = secret
        self._algorithm = algorithm
        self._issuer = issuer
        self._ttl_seconds = ttl_seconds

    def issue(self, account: AccountRecord) -> IssuedToken:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(account.id),
            "email": account.email,
            "iss": self._issuer,
            "iat": now,
            "exp": now + timedelta(seconds=self._ttl_seconds),
        }
        token = jwt.encode(payload, self._secret, algorithm=self._algorithm)
        return IssuedToken(access_token=token, expires_in=self._ttl_seconds)

    def decode(self, token: str) -> TokenClaims:
        try:
            payload = jwt.decode(
                token,
                self._secret,
                algorithms=[self._algorithm],  # pinned: never trust the token's own "alg"
                issuer=self._issuer,
                options={"require": ["exp", "iat", "sub", "iss"]},
            )
            return TokenClaims(
                account_id=int(payload["sub"]),
                email=payload["email"],
                expires_at=datetime.fromtimestamp(payload["exp"], tz=timezone.utc),
            )
        except (jwt.PyJWTError, KeyError, ValueError) as exc:
            raise InvalidTokenError(str(exc)) from exc
