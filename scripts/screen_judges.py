"""Stage 1 judge screening (owner 2026-12-01; no generation). Adjudicator first pass: each candidate re-decides the 33 labelled flags
(recall, specificity, threshold 0.90) and the stored GOLD-T5 flags (agreement with the stored 3-vote Opus decisions). Auditor: each
candidate audits the stored GOLD-T5 calls; agreement with the stored Opus audit per call (a missed Opus rejection counts as lost recall;
Opus verdicts are the reference, not ground truth). Shares the $12 budget folder. Usage: screen_judges.py --out <pool out> [--mock]"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
import screen_stage1 as S  # noqa: E402

SOURCE = Path.home() / "zen_experiments/gold-t5"
ADJUDICATORS = ["screen-sonnet-low", "screen-flash38-low", "screen-flash38-minimal", "screen-lite-low"]
AUDITORS = ["screen-sonnet-low", "screen-flash38-low", "screen-lite-low"]


def stored(source: Path) -> tuple[list[dict], list[dict]]:
    flags, calls = [], []
    for f in sorted((source / "calls").glob("*.json")):
        d = json.loads(f.read_text()); side = d.get("side") or {}
        flags += [{**a, "call": d["plan"]["plan_id"]} for a in side.get("adjudications") or [] if a.get("evidence") and a.get("decision")]
        runs = side.get("audit_runs") or []
        if runs and side.get("final_turns"):
            calls.append({"call": d["plan"]["plan_id"], "d": d, "rejected": any(r.get("failures") for r in runs)})
    return flags, calls


def agreement(pairs: list[tuple[bool, bool]]) -> dict:
    """pairs of (reference says defect, candidate says defect)."""
    pos = [c for r, c in pairs if r]; neg = [c for r, c in pairs if not r]
    return {"n": len(pairs), "recall": round(sum(pos) / len(pos), 3) if pos else None, "n_defects": len(pos),
            "specificity": round(sum(not c for c in neg) / len(neg), 3) if neg else None, "n_clean": len(neg)}


async def adjudicator(profile: str, client, flags: list[dict]) -> dict:
    from zen.engine import adjudicator as AJ
    dc = await AJ.drift_check(client, ref_prefix=f"screen-{profile}-drift")
    pairs = []
    for i, f in enumerate(flags):
        r = await AJ.adjudicate(client, f["evidence"], f"screen-{profile}-stored-{i}")
        pairs.append((f["decision"] == "keep", r["decision"] == "keep"))
    return {"labelled": {k: dc.get(k) for k in ("items", "recall", "specificity", "pass")}, "stored_flags_vs_opus": agreement(pairs)}


async def auditor(profile: str, client, calls: list[dict]) -> dict:
    from zen.engine.audit_gate import audit, mark_tool_outcomes, policy_context, screen_view
    pairs, errors = [], 0
    for c in calls:
        d = c["d"]; tr = d["trace"]; prompt = tr.get("agent_system_prompt") or ""
        try:
            got = await audit(mark_tool_outcomes(d["side"]["final_turns"], tr.get("events") or []), d["plan"], tr.get("language"), client,
                              screen=screen_view(prompt), policies=policy_context(prompt))
        except Exception:  # noqa: BLE001  counted, never read as a pass or a fail
            errors += 1; continue
        pairs.append((c["rejected"], bool(got)))
    return {"calls_vs_opus": agreement(pairs), "errors": errors}


async def run(out: Path, mock: bool, source: Path = SOURCE, clients=None) -> dict:
    from zen.providers.base import make_client
    flags, calls = stored(source); res: dict = {"stored_flags": len(flags), "stored_calls": len(calls), "adjudicator": {}, "auditor": {}}
    led = out / "judges" / "api_ledger.jsonl"; led.parent.mkdir(parents=True, exist_ok=True)
    checked = None
    if not mock and clients is None:
        f = out / "checks" / "CANARY.json"
        if not f.exists(): sys.exit("run the screening pool first: no model check on file")
        checked = {r["alias"] for r in json.loads(f.read_text())["aliases"] if r["passed"]}
    for role, names, fn, data in (("adjudicator", ADJUDICATORS, adjudicator, flags), ("auditor", AUDITORS, auditor, calls)):
        for p in names:
            if checked is not None and p not in checked: res[role][p] = {"skipped": "model check not passed"}; continue
            before = S.cost(led.parent)
            try:
                res[role][p] = await fn(p, clients(p) if clients else make_client(p, ledger_path=led, cache=False), data)
            except Exception as e:  # noqa: BLE001
                res[role][p] = {"error": f"{type(e).__name__}: {e}"[:300]}
            res[role][p]["usd"] = round(S.cost(led.parent) - before, 5)
            (out / "JUDGES.json").write_text(json.dumps(res, indent=1)); print(role, p, json.dumps(res[role][p]), flush=True)
    return res


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--cap-usd", type=float, default=12.0)
    ap.add_argument("--mock", action="store_true"); a = ap.parse_args()
    if a.cap_usd > 12.0: sys.exit("the owner's cap for stage 1 screening is $12")
    out = Path(a.out).expanduser(); clients = None
    if a.mock:
        from zen.engine.v3_mock import MockV3
        clients = lambda p: MockV3("adjudicator")   # noqa: E731
    else:
        os.environ.update({"ZEN_SPEND_CAP_USD": str(a.cap_usd), "ZEN_BUDGET_LEDGER_DIRS": str(out)})
    asyncio.run(run(out, a.mock, clients=clients))


if __name__ == "__main__":
    main()
