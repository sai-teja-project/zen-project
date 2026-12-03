"""Disk cache for heavy, deterministic test fixtures (owner 2026-12-03, dev-loop item 4).
A fixture result is pickled under ~/.cache/zen_test_fixtures/<name>-<key>.pkl, where key = sha256 of every src/zen/**/*.py, registries/** and configs/** file
(content, not mtime) plus any extra paths (e.g. a stored run). Any change to code, registries or inputs changes the key, so a stale result is never reused.
Within a pytest-xdist run the first worker builds it under a file lock and the others load it. ZEN_FIXTURE_CACHE=0 disables the cache."""
from __future__ import annotations

import fcntl
import hashlib
import os
import pickle
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = Path(os.environ.get("ZEN_FIXTURE_CACHE_DIR", Path.home() / ".cache/zen_test_fixtures"))


def tree_key(extra: tuple[Path, ...] = ()) -> str:
    h = hashlib.sha256()
    roots = [ROOT / "src/zen", ROOT / "registries", ROOT / "configs", *extra]
    for r in roots:
        files = [r] if r.is_file() else sorted(p for p in r.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix not in (".pyc", ".log"))
        for p in files:
            try: h.update(str(p.relative_to(ROOT) if ROOT in p.parents else p).encode()); h.update(p.read_bytes())
            except OSError: continue
    return h.hexdigest()[:20]


def cached(name: str, build, extra: tuple[Path, ...] = ()):
    if os.environ.get("ZEN_FIXTURE_CACHE", "1") == "0": return build()
    DIR.mkdir(parents=True, exist_ok=True); f = DIR / f"{name}-{tree_key(extra)}.pkl"
    with open(DIR / f"{name}.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        try:
            if f.exists():
                try: return pickle.loads(f.read_bytes())
                except Exception: f.unlink(missing_ok=True)          # unreadable or from another python/pydantic: rebuild
            v = build()
            try:
                fd, tmp = tempfile.mkstemp(dir=DIR); os.write(fd, pickle.dumps(v)); os.close(fd); os.replace(tmp, f)
                for old in DIR.glob(f"{name}-*.pkl"):                 # keep only the current key
                    if old != f: old.unlink(missing_ok=True)
            except Exception: pass                                    # an unpicklable value simply is not cached
            return v
        finally:
            fcntl.flock(lk, fcntl.LOCK_UN)
