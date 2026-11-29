"""Password hasher and JWT adapters."""

from datetime import datetime, timedelta, timezone

import jwt
import pytest

from backend.login_service.login_adapters import JwtTokenIssuer, ScryptPasswordHasher
from backend.login_service.login_ports import InvalidTokenError
from backend.login_service.login_schemas import AccountRecord

SECRET = "unit-test-secret-that-is-long-enough-for-hs256"


@pytest.fixture
def hasher() -> ScryptPasswordHasher:
    return ScryptPasswordHasher(n=2**4)  # cheap cost: algorithm is identical


def make_issuer(**overrides) -> JwtTokenIssuer:
    params = {"secret": SECRET, "algorithm": "HS256", "issuer": "test", "ttl_seconds": 60}
    return JwtTokenIssuer(**{**params, **overrides})


ACCOUNT = AccountRecord(id=7, email="a@example.com", name="A", password_hash="x")


def test_hash_round_trip_and_salting(hasher):
    first, second = hasher.hash("secret-pass"), hasher.hash("secret-pass")

    assert first != second  # random salt
    assert "secret-pass" not in first
    assert hasher.verify("secret-pass", first) is True
    assert hasher.verify("other-pass", first) is False


def test_verify_without_hash_or_with_garbage_is_false(hasher):
    assert hasher.verify("secret-pass", None) is False
    assert hasher.verify("secret-pass", "garbage") is False
    assert hasher.verify("secret-pass", "bcrypt$1$2$3$4$5") is False


def test_token_round_trip():
    issuer = make_issuer()

    issued = issuer.issue(ACCOUNT)
    claims = issuer.decode(issued.access_token)

    assert issued.expires_in == 60
    assert claims.account_id == 7
    assert claims.email == "a@example.com"
    assert claims.expires_at > datetime.now(timezone.utc)


def test_token_signed_with_another_secret_is_rejected():
    token = make_issuer(secret="x" * 40).issue(ACCOUNT).access_token

    with pytest.raises(InvalidTokenError):
        make_issuer().decode(token)


def test_token_from_another_issuer_is_rejected():
    token = make_issuer(issuer="someone-else").issue(ACCOUNT).access_token

    with pytest.raises(InvalidTokenError):
        make_issuer().decode(token)


def test_expired_token_is_rejected():
    token = make_issuer(ttl_seconds=-1).issue(ACCOUNT).access_token

    with pytest.raises(InvalidTokenError):
        make_issuer().decode(token)


def test_unsigned_token_is_rejected():
    now = datetime.now(timezone.utc)
    forged = jwt.encode(
        {"sub": "7", "email": "a@example.com", "iss": "test", "iat": now, "exp": now + timedelta(minutes=5)},
        key=None,
        algorithm="none",
    )

    with pytest.raises(InvalidTokenError):
        make_issuer().decode(forged)


def test_token_without_required_claims_is_rejected():
    token = jwt.encode({"sub": "7"}, SECRET, algorithm="HS256")

    with pytest.raises(InvalidTokenError):
        make_issuer().decode(token)
