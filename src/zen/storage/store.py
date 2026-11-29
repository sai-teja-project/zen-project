"""JSONL storage with a fixed dataset layout. Portable and diff-friendly; SQLite is only a derived index."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Iterable, Type, TypeVar

from pydantic import BaseModel

from zen.paths import DATA

T = TypeVar("T", bound=BaseModel)


def append_jsonl(path: Path, rows: Iterable[Any]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with path.open("a", encoding="utf-8") as f:
        for r in rows:
            f.write((r.model_dump_json() if isinstance(r, BaseModel) else json.dumps(r, ensure_ascii=False)) + "\n")
            n += 1
    return n


def write_jsonl(path: Path, rows: Iterable[Any]) -> int:
    if path.exists():
        path.unlink()
    return append_jsonl(path, rows)


def read_jsonl(path: Path, model: Type[T] | None = None) -> list[Any]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            out.append(model.model_validate_json(line) if model else json.loads(line))
    return out


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Dataset:
    """data/datasets/<name>/ — one benchmark-construction dataset (generation side)."""

    def __init__(self, name: str, root: Path | None = None):
        self.name = name
        self.dir = (root or DATA / "datasets") / name
        self.dir.mkdir(parents=True, exist_ok=True)

    def p(self, rel: str) -> Path:
        return self.dir / rel

    configs = property(lambda s: s.p("configs.jsonl"))
    attempts = property(lambda s: s.p("attempts.jsonl"))
    raw = property(lambda s: s.p("traces/raw.jsonl"))
    validated = property(lambda s: s.p("traces/validated.jsonl"))
    rejected = property(lambda s: s.p("traces/rejected.jsonl"))
    reports = property(lambda s: s.p("validation_reports.jsonl"))
    checkpoints = property(lambda s: s.p("checkpoints.jsonl"))
    boundary_log = property(lambda s: s.p("boundary_log.jsonl"))
    ledger = property(lambda s: s.p("ledger.jsonl"))
    coverage_db = property(lambda s: s.p("coverage.sqlite"))


def execution_dir(benchmark: str, model: str) -> Path:
    d = DATA / "execution_results" / benchmark / model.replace("/", "_")
    d.mkdir(parents=True, exist_ok=True)
    return d
