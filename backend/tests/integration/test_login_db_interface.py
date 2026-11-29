"""LoginDbInterface against a real (throwaway) SQLite database."""

import pytest

from backend.login_service.login_db_interface import LoginDbInterface
from backend.login_service.login_ports import DuplicateAccountError


async def test_add_and_read_back(login_session):
    repository = LoginDbInterface(login_session)

    created = await repository.add("a@example.com", "A", "hash")

    assert created.id is not None
    assert (await repository.get_by_email("a@example.com")).id == created.id
    assert (await repository.get_by_id(created.id)).password_hash == "hash"
    assert await repository.get_by_email("missing@example.com") is None
    assert await repository.get_by_id(999) is None


async def test_duplicate_email_raises_domain_error_and_session_stays_usable(login_session):
    repository = LoginDbInterface(login_session)
    await repository.add("a@example.com", "A", "hash")

    with pytest.raises(DuplicateAccountError):
        await repository.add("a@example.com", "Other", "hash2")

    await repository.ping()  # session was rolled back, not left broken


async def test_ping(login_session):
    await LoginDbInterface(login_session).ping()
