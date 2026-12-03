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


# test-env/1 (owner 2026-11-30): the header says whether the private, gitignored data is visible, so environmental failures are not
# mistaken for new ones. In a fresh worktree run scripts/link_private_data.py first.
def pytest_report_header(config):
    import sys as _sys
    _sys.path.insert(0, str(ROOT / "scripts"))
    try:
        from link_private_data import missing
        m = missing(ROOT)
    except Exception as e:                                      # never break collection over the header
        return f"private data: unknown ({type(e).__name__})"
    return ("private data: all linked" if not m else
            f"private data: {len(m)} path(s) MISSING ({', '.join(m[:4])}{', ...' if len(m) > 4 else ''}); run scripts/link_private_data.py")


# test-env/1b (owner 2026-11-30): when private data exists on this machine but is not linked, say so loudly at the end of the run
# (and tests/test_private_data_linked.py fails), so environmental failures are never mistaken for, or hidden among, real ones.
def pytest_terminal_summary(terminalreporter, exitstatus, config):
    import sys as _sys
    _sys.path.insert(0, str(ROOT / "scripts"))
    try:
        from link_private_data import SOURCES, missing
        m = missing(ROOT) if any(s.is_dir() for s in SOURCES) else []
    except Exception:
        return
    if m:
        terminalreporter.section("PRIVATE DATA NOT LINKED", sep="!", red=True, bold=True)
        terminalreporter.write_line(f"{len(m)} private path(s) missing: {', '.join(m)}", red=True)
        terminalreporter.write_line("Failures and skips in this run may be environmental. Run: python scripts/link_private_data.py", red=True)


# dev-loop tiers (owner 2026-12-03): tests listed in tests/slow_tests.txt (>= 5 s in the parallel profile) are auto-marked `slow`.
#   affected + gate KATs after each edit; `-m "not slow"` (the fast suite) before a commit; everything before a paid run, a freeze, an export, and nightly.
def pytest_configure(config):
    config.addinivalue_line("markers", "slow: heavy replay/fixture test (listed in tests/slow_tests.txt); excluded from the fast suite (-m 'not slow')")


def _slow_keys() -> set[str]:
    f = Path(__file__).with_name("slow_tests.txt")
    return {l.strip() for l in f.read_text().splitlines() if l.strip() and not l.startswith("#")} if f.exists() else set()


def pytest_collection_modifyitems(config, items):
    slow = _slow_keys()
    for it in items:
        parts = it.nodeid.split("::"); key = ".".join([parts[0][:-3].replace("/", "."), *parts[1:-1]]) + "::" + parts[-1]
        if key in slow: it.add_marker(pytest.mark.slow)
