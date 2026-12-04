"""Mandatory drift check for the CURRENT adjudicator version (amendment 23 / owner 2026-12-02): 33 labelled cases x 3 Opus votes through engine-claude-opus.
Writes <out>/DRIFT_CHECK.json (the file the screening pool reuses via --drift-file). Counts against the shared cap (--budget-dir). Full parallel votes, no sequential skipping.
Usage: adjudicate_drift_run.py --out DIR [--budget-dir DIR] [--cap-usd 12] [--max-usd 1.6]"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))


async def main_async(a) -> dict:
    from zen.engine import adjudicator as AJ
    from zen.providers.base import make_client
    out = Path(a.out).expanduser(); out.mkdir(parents=True, exist_ok=True); bud = Path(a.budget_dir).expanduser() if a.budget_dir else out
    os.environ.update({"ZEN_SPEND_CAP_USD": str(a.cap_usd), "ZEN_BUDGET_LEDGER_DIRS": str(bud)})
    cl = make_client(os.environ.get("ZEN_ADJUDICATOR_PROFILE") or "engine-claude-opus", ledger_path=out / "api_ledger.jsonl", cache=False)   # COST-1: the route under test
    dc = await AJ.drift_check(cl, ref_prefix="s2-drift")
    rows = [json.loads(l) for l in open(out / "api_ledger.jsonl") if l.strip()]; spent = sum(r.get("cost_usd") or 0 for r in rows)
    dc["spend_usd"] = round(spent, 4); dc["engine_prices"] = "engine price table ($5/$25 Opus); provider-basis is about 20% lower (docs/cost/OPUS_CACHE_PROBE.md)"
    (out / "DRIFT_CHECK.json").write_text(json.dumps(dc, ensure_ascii=False, indent=1))
    return {k: dc[k] for k in ("version", "items", "recall", "specificity", "pass", "spend_usd")}


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--budget-dir"); ap.add_argument("--cap-usd", type=float, default=12.0); ap.add_argument("--max-usd", type=float, default=1.6); a = ap.parse_args()
    if a.cap_usd > 12.0: sys.exit("the screening cap is $12")
    r = asyncio.run(main_async(a)); print(json.dumps(r))
    if r["spend_usd"] > a.max_usd: print(f"WARNING: spend ${r['spend_usd']} exceeded the planned ${a.max_usd}")
    sys.exit(0 if r["pass"] else 3)


if __name__ == "__main__":
    main()
