"""Structural tests for the login microservice's hexagonal boundaries and independence."""

import re
from pathlib import Path

from backend.login_service import login_ports
from backend.login_service.login_adapters import JwtTokenIssuer, ScryptPasswordHasher
from backend.login_service.login_db_interface import LoginDbInterface
from backend.tests.login_fakes import FakeAccountRepository, FakePasswordHasher

LOGIN_ROOT = Path(__file__).resolve().parents[2] / "login_service"

# Imports of the main application (anything under `backend.` that is not login_service)
MAIN_APP_IMPORT = re.compile(
    r"^\s*(?:from|import)\s+backend(?:\.(?!login_service\b)\w+|\s+import\b)", re.MULTILINE
)
# The core may not know about frameworks or infrastructure.
CORE_FORBIDDEN_IMPORT = re.compile(
    r"^\s*(?:from|import)\s+(?:sqlalchemy|jwt|hashlib|redis)\b", re.MULTILINE
)
CORE_MODULES = ("login_service.py", "login_ports.py", "login_schemas.py")


def _modules():
    return [m for m in LOGIN_ROOT.rglob("*.py") if "__pycache__" not in m.parts]


def test_login_service_is_independent_of_the_main_application():
    offenders = [
        m.name for m in _modules() if MAIN_APP_IMPORT.search(m.read_text(encoding="utf-8"))
    ]

    assert offenders == []


def test_core_never_imports_infrastructure():
    offenders = [
        name
        for name in CORE_MODULES
        if CORE_FORBIDDEN_IMPORT.search((LOGIN_ROOT / name).read_text(encoding="utf-8"))
    ]

    assert offenders == []


def _assert_satisfies(port, implementation):
    missing = [
        name for name in port.__protocol_attrs__ if not callable(getattr(implementation, name, None))
    ]
    assert missing == [], f"{type(implementation).__name__} is missing {missing}"


def test_adapters_and_fakes_satisfy_the_declared_ports():
    token_issuer = JwtTokenIssuer("s" * 40, "HS256", "test", 60)

    _assert_satisfies(login_ports.AccountRepository, LoginDbInterface(session=None))  # type: ignore[arg-type]
    _assert_satisfies(login_ports.AccountRepository, FakeAccountRepository())
    _assert_satisfies(login_ports.PasswordHasher, ScryptPasswordHasher(n=2**4))
    _assert_satisfies(login_ports.PasswordHasher, FakePasswordHasher())
    _assert_satisfies(login_ports.TokenIssuer, token_issuer)
