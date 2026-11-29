"""LoginService unit tests: the core with in-memory ports."""

import pytest
from fastapi import HTTPException

from backend.login_service.login_adapters import JwtTokenIssuer
from backend.login_service.login_schemas import AccountCreate, LoginRequest
from backend.login_service.login_service import LoginService
from backend.tests.login_fakes import FakeAccountRepository, FakePasswordHasher

PASSWORD = "correct horse battery"


def make_tokens(ttl_seconds: int = 60) -> JwtTokenIssuer:
    return JwtTokenIssuer(
        secret="unit-test-secret-that-is-long-enough-for-hs256",
        algorithm="HS256",
        issuer="test-issuer",
        ttl_seconds=ttl_seconds,
    )


@pytest.fixture
def accounts() -> FakeAccountRepository:
    return FakeAccountRepository()


@pytest.fixture
def service(accounts) -> LoginService:
    return LoginService(accounts=accounts, hasher=FakePasswordHasher(), tokens=make_tokens())


async def register(service: LoginService, email: str = "Buyer@Example.com"):
    return await service.register(AccountCreate(email=email, name="Buyer", password=PASSWORD))


async def test_register_stores_hash_and_normalizes_email(service, accounts):
    created = await register(service)

    assert created.email == "buyer@example.com"
    assert accounts.accounts[created.id].password_hash == f"hashed:{PASSWORD}"


async def test_register_rejects_duplicate_email(service, accounts):
    await register(service)

    with pytest.raises(HTTPException) as exc_info:
        await register(service, email="BUYER@example.com")

    assert exc_info.value.status_code == 409
    assert accounts.add_calls == 1


async def test_register_maps_a_lost_race_to_409(service, accounts):
    accounts.raise_duplicate_on_add = True

    with pytest.raises(HTTPException) as exc_info:
        await register(service)

    assert exc_info.value.status_code == 409


async def test_login_returns_token_that_verifies(service):
    created = await register(service)

    token = await service.login(LoginRequest(email="buyer@example.com", password=PASSWORD))
    result = await service.verify(token.access_token)

    assert token.token_type == "bearer"
    assert token.expires_in == 60
    assert result.valid is True
    assert result.user_id == created.id
    assert result.email == "buyer@example.com"


@pytest.mark.parametrize(
    ("email", "password"),
    [
        ("buyer@example.com", "wrong password"),
        ("nobody@example.com", PASSWORD),
    ],
)
async def test_login_failures_are_indistinguishable(service, email, password):
    await register(service)

    with pytest.raises(HTTPException) as exc_info:
        await service.login(LoginRequest(email=email, password=password))

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Invalid email or password"


async def test_login_rejects_deactivated_account(service, accounts):
    created = await register(service)
    accounts.accounts[created.id] = created.model_copy(update={"is_active": False})

    with pytest.raises(HTTPException) as exc_info:
        await service.login(LoginRequest(email="buyer@example.com", password=PASSWORD))

    assert exc_info.value.status_code == 401


async def test_verify_reports_invalid_for_garbage_and_expired_tokens(accounts):
    expired_service = LoginService(accounts, FakePasswordHasher(), make_tokens(ttl_seconds=-10))
    await register(expired_service)
    expired = await expired_service.login(LoginRequest(email="buyer@example.com", password=PASSWORD))

    assert (await expired_service.verify("not-a-jwt")).valid is False
    assert (await expired_service.verify(expired.access_token)).valid is False


async def test_verify_rejects_token_for_deactivated_account(service, accounts):
    created = await register(service)
    token = await service.login(LoginRequest(email="buyer@example.com", password=PASSWORD))
    accounts.accounts[created.id] = created.model_copy(update={"is_active": False})

    assert (await service.verify(token.access_token)).valid is False


async def test_get_me_returns_account_or_401(service):
    created = await register(service)
    token = await service.login(LoginRequest(email="buyer@example.com", password=PASSWORD))

    assert (await service.get_me(token.access_token)).id == created.id

    with pytest.raises(HTTPException) as exc_info:
        await service.get_me("not-a-jwt")
    assert exc_info.value.status_code == 401


async def test_check_database_propagates_failure(service, accounts):
    await service.check_database()

    accounts.fail_ping = True
    with pytest.raises(ConnectionError):
        await service.check_database()
