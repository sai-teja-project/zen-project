import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("ZEN_HOME", str(ROOT))


# ---- zero-network guarantee (C+ phase 0, 2026-11-24) --------------------------------------------------------------
# Any INET connect/send or name lookup raises. Installed at import, so collection-time code and code that bypasses
# fixtures are covered too; the autouse fixture re-checks it for every test. AF_UNIX stays usable (asyncio, local IPC).
import socket as _socket

import pytest


class NetworkBlocked(RuntimeError):
    pass


_ATTEMPTS: list[str] = []


def _blocked(name):
    def f(*a, **k):
        _ATTEMPTS.append(name)
        raise NetworkBlocked(f"network is blocked in tests: {name}")
    f._zen_blocked = True
    return f


class _NoNetSocket(_socket.socket):
    def _guard(self, name):
        if self.family in (_socket.AF_INET, _socket.AF_INET6):
            _ATTEMPTS.append(name)
            raise NetworkBlocked(f"network is blocked in tests: socket.{name}")

    def connect(self, *a):
        self._guard("connect"); return super().connect(*a)

    def connect_ex(self, *a):
        self._guard("connect_ex"); return super().connect_ex(*a)

    def sendto(self, *a):
        self._guard("sendto"); return super().sendto(*a)


_socket.socket = _NoNetSocket
_socket.create_connection = _blocked("socket.create_connection")
_socket.getaddrinfo = _blocked("socket.getaddrinfo")


@pytest.fixture(autouse=True)
def no_network(request):
    """Fails a test that tried the network, even if the code under test swallowed the error."""
    assert _socket.socket is _NoNetSocket and getattr(_socket.getaddrinfo, "_zen_blocked", False)
    n = len(_ATTEMPTS)
    yield
    if "expects_network_block" not in request.keywords:
        assert len(_ATTEMPTS) == n, f"test attempted network access: {_ATTEMPTS[n:]}"


def pytest_configure(config):
    config.addinivalue_line("markers", "expects_network_block: deliberately trips the network guard")
