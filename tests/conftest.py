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


# ---- private-files skip (privacy incident #3, 2026-11-29) ---------------------------------------------------------
# Production-derived files live only in ~/zen_private_prod/repo_local (symlinked locally, never tracked). A test whose failure is
# caused by one of THESE files being missing is reported as skipped; any other failure is unchanged.
PRIVATE_FILES = [
    "registries/empirical/automotive_aggregates_v1.json", "registries/empirical/convozen_prod_sample_2026-11.json",
    "registries/linguistic/agent_turn_function_reference_v1.json", "registries/linguistic/production_labels_automotive_v1.json",
    "registries/linguistic/realism_reference_automotive_v1.json", "registries/linguistic/realism_reference_goodcalls_v1.json",
    "registries/linguistic/realism_reference_heldout_v1.json", "registries/linguistic/realism_reference_multilingual_v1.json",
    "registries/linguistic/stt_production_formats.yaml", "tests/fixtures/integrity"]


def _missing_private(exc) -> str | None:
    seen = set()
    while exc is not None and id(exc) not in seen:
        seen.add(id(exc))
        if isinstance(exc, FileNotFoundError):
            fn = str(exc.filename or exc)
            for rel in PRIVATE_FILES:
                if rel in fn and not (ROOT / rel).exists():
                    return rel
        exc = exc.__cause__ or exc.__context__
    return None


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    out = yield
    rep = out.get_result()
    if rep.failed and call.excinfo is not None:
        rel = _missing_private(call.excinfo.value)
        if rel:
            rep.outcome = "skipped"; rep.longrepr = (str(item.fspath), item.location[1] or 0, f"Skipped: private file missing: {rel}")


def pytest_collection_modifyitems(config, items):
    """tests that glob the private fixture directory collect nothing when it is missing: skip them explicitly."""
    fix = ROOT / "tests/fixtures/integrity"
    if fix.exists(): return
    cache = {}
    for it in items:
        f = str(it.fspath)
        if f not in cache:
            try: cache[f] = "fixtures/integrity" in Path(f).read_text()
            except OSError: cache[f] = False
        if cache[f]:
            it.add_marker(pytest.mark.skip(reason="private file missing: tests/fixtures/integrity"))
