"""Session budget governor (governor/1, 2026-11-24). With ZEN_BUDGET_LEDGER_DIRS (colon-separated folders) and ZEN_SPEND_CAP_USD
set, every provider request is refused when recorded spend + reserved in-flight worst case + this request's worst case would
pass the cap. Requests whose cost is unknown (failed, no usage returned) are charged their worst case. Processes share the
ledgers and a lock file, so the cap holds across subprocesses."""
from __future__ import annotations

import fcntl
import json
import os
from pathlib import Path


def enabled() -> bool:
    return bool(os.environ.get("ZEN_BUDGET_LEDGER_DIRS") and os.environ.get("ZEN_SPEND_CAP_USD"))


def _dirs() -> list[Path]:
    return [Path(d) for d in os.environ["ZEN_BUDGET_LEDGER_DIRS"].split(":") if d]


def spent() -> float:
    t = 0.0
    for d in _dirs():
        for f in d.rglob("api_ledger.jsonl"):
            for l in f.read_text().splitlines():
                if l.strip():
                    r = json.loads(l); t += (r.get("cost_usd") or 0.0) or (r.get("worst_case_usd") or 0.0 if r.get("cost_unknown") else 0.0)
    return t


class Reservation:
    """Reserve a request's expected upper cost while it is in flight."""

    def __init__(self, usd: float):
        self.usd, self.ok = usd, False
        self.f = _dirs()[0] / "GOVERNOR_INFLIGHT.json"; self.f.parent.mkdir(parents=True, exist_ok=True)

    def _edit(self, fn):
        with open(self.f.with_suffix(".lock"), "w") as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            d = json.loads(self.f.read_text()) if self.f.exists() else {}
            d = {k: v for k, v in d.items() if os.path.exists(f"/proc/{k.split(':')[0]}")}      # dead processes release
            out = fn(d); self.f.write_text(json.dumps(d)); return out

    def acquire(self) -> bool:
        self.key = f"{os.getpid()}:{id(self)}"

        def fn(d):
            if spent() + sum(d.values()) + self.usd > float(os.environ["ZEN_SPEND_CAP_USD"]):
                return False
            d[self.key] = self.usd; return True
        self.ok = self._edit(fn); return self.ok

    def release(self) -> None:
        if self.ok:
            self._edit(lambda d: d.pop(self.key, None)); self.ok = False


def inflight() -> float:
    f = _dirs()[0] / "GOVERNOR_INFLIGHT.json"
    try:
        d = json.loads(f.read_text()) if f.exists() else {}
    except (OSError, ValueError):
        return 0.0
    return sum(v for k, v in d.items() if os.path.exists(f"/proc/{k.split(':')[0]}"))


def fit_max_tokens(max_tokens: int, worst_usd: float, out_per_mtok: float, floor: int) -> int | None:
    """budget-fit/1 (v2.5 A2, 2026-11-28): the largest max_tokens whose worst case still fits under the cap, if that is >= the stage
    floor; None when no clamp is needed or none fits (the reservation then refuses as before). The cap guarantee is unchanged: the
    clamped request's worst case is still reserved in full."""
    if not out_per_mtok or not floor:
        return None
    room = float(os.environ["ZEN_SPEND_CAP_USD"]) - spent() - inflight()
    if worst_usd <= room:
        return None
    inp_part = worst_usd - max_tokens * out_per_mtok / 1e6
    tokens = int((room - inp_part) * 1e6 / out_per_mtok)
    return tokens if tokens >= floor else None
