"""lessons-report/1: counts by category and status, lessons with no enforcing test, enforcing tests that do not exist, and
recurrences per run. Usage: lessons_report.py [--json out.json]"""
from __future__ import annotations

import argparse
import collections
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LEDGER = REPO / "docs/lessons/LESSONS.jsonl"
SCHEMA_KEYS = {"id", "date", "run", "category", "what_failed", "evidence", "root_cause", "safeguard", "status", "enforced_by", "recurrence_of"}
CATS = {"agent", "caller", "world", "detector", "process"}
STATUS = {"open", "proposed", "approved", "enforced"}
KINDS = {"kat", "assertion", "gate_fix", "protocol_step", "audit_item"}


def load(p: Path = LEDGER) -> list[dict]:
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


def test_exists(tid: str) -> bool:
    f, _, name = tid.partition("::")
    p = REPO / f
    return p.exists() and bool(re.search(rf"def {re.escape(name)}\(", p.read_text()))


def problems(ls: list[dict]) -> list[str]:
    out = []; ids = [l["id"] for l in ls]
    if len(ids) != len(set(ids)): out.append("duplicate ids")
    for l in ls:
        if set(l) != SCHEMA_KEYS: out.append(f"{l.get('id')}: keys {sorted(set(l) ^ SCHEMA_KEYS)}")
        if l.get("category") not in CATS: out.append(f"{l['id']}: category {l.get('category')}")
        if l.get("status") not in STATUS: out.append(f"{l['id']}: status {l.get('status')}")
        if (l.get("safeguard") or {}).get("kind") not in KINDS: out.append(f"{l['id']}: safeguard kind")
        if l.get("status") == "enforced" and not l.get("enforced_by"): out.append(f"{l['id']}: enforced without a test")
        for t in l.get("enforced_by") or []:
            if not test_exists(t): out.append(f"{l['id']}: enforcing test not found: {t}")
        if l.get("recurrence_of") and l["recurrence_of"] not in ids: out.append(f"{l['id']}: recurrence_of unknown id")
    return out


def report(ls: list[dict]) -> dict:
    return {"total": len(ls), "by_status": dict(collections.Counter(l["status"] for l in ls)),
            "by_category": dict(collections.Counter(l["category"] for l in ls)),
            "no_enforcing_test": [l["id"] for l in ls if not l["enforced_by"]],
            "open": [{"id": l["id"], "run": l["run"], "what": l["what_failed"]} for l in ls if l["status"] == "open"],
            "recurrences": [{"id": l["id"], "run": l["run"], "recurrence_of": l["recurrence_of"]} for l in ls if l["recurrence_of"]],
            "recurrences_per_run": dict(collections.Counter(l["run"] for l in ls if l["recurrence_of"])),
            "problems": problems(ls)}


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--json"); a = ap.parse_args()
    r = report(load())
    if a.json: Path(a.json).write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(json.dumps(r, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
