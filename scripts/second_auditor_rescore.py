"""Second-auditor reliability, step 0 (RELIABILITY_PLAN.md): FREE offline re-scoring of stored DeepSeek/GLM claims against the existing Opus 3-vote fact-checks. No model calls.
Unit = one judge claim that was fact-checked (majority of 3 Opus votes: real_error if >=2). Validator B0 (the part of validator B that stored data supports; stored claims carry no verbatim quote):
 (i) every cited turn id exists in the call, (ii) the claim cites at least one turn id, (iii) the reason shares a content token (>=4 chars or any digit string) with the cited turn text.
Reports, per judge and pooled: claims, real, survive-B0, precision of survivors vs dropped, recall of real errors kept. Counts only; no text. Usage: second_auditor_rescore.py"""
from __future__ import annotations

import collections
import glob
import json
import re
import sys
from pathlib import Path

HOME = Path.home(); F1 = HOME / "zen_experiments/filter1"; SC = HOME / "zen_experiments/screen-hydrogen/run"
TOK = re.compile(r"[^\W_]{4,}|\d+", re.U)


def event_text(call: dict) -> dict:
    out = {}
    for e in call["trace"]["events"]: out[e["id"]] = " ".join(str(e.get(k) or "") for k in ("text", "delivered_text", "raw_text", "tool_name", "arguments", "result", "error"))
    return out


def b0(defect: dict, ev: dict) -> bool:
    ids = defect.get("turn_ids") or []
    if not ids or any(i not in ev for i in ids): return False
    reason = {t.lower() for t in TOK.findall(defect.get("reason") or "")}; cited = {t.lower() for t in TOK.findall(" ".join(ev[i] for i in ids))}
    return bool(reason & cited)


def majority(votes: dict, i: int) -> bool | None:
    vs = [v[i]["verdict"] for v in votes.values() if i < len(v)]
    return None if not vs else vs.count("real_error") >= 2


def rows_filter1() -> list[dict]:
    import filter1_factcheck as FC
    from filter1_panel import manifest
    mf = {m["id"]: m for m in manifest()}; res: dict = {}
    for f in (F1 / "results").glob("*.json"):
        d = json.loads(f.read_text()); res.setdefault(d["judge"], {})[d["id"]] = d
    votes = collections.defaultdict(dict)
    for f in (F1 / "factcheck").glob("*.json"):
        d = json.loads(f.read_text())
        if d.get("result"): votes[d["id"]][d["vote"]] = d["result"]["claims"]
    out = []
    for cid, v in votes.items():
        m = mf.get(cid)
        if not m or not m["stored_spotless"]: continue                    # escape claims only (claims_for order = opus, deepseek, glm, dedup by turn ids + kind)
        call = json.loads(Path(m["file"]).read_text()); ev = event_text(call); seen = {}; order = []
        for j in ("opus", "deepseek", "glm"):
            for d in (((res.get(j, {}).get(cid) or {}).get("result") or {}).get("defects") or []):
                key = (tuple(d.get("turn_ids") or []), d.get("kind"))
                if key in seen: seen[key]["by"].add(j); continue
                seen[key] = {"d": d, "by": {j}}; order.append(key)
        for i, key in enumerate(order):
            r = majority(v, i)
            if r is not None: out.append({"call": cid, "by": sorted(seen[key]["by"]), "real": r, "b0": b0(seen[key]["d"], ev), "src": "filter1"})
    return out


def rows_screen() -> list[dict]:
    OUT = SC / "escape_check"; out = []
    votes = collections.defaultdict(dict)
    for f in OUT.glob("fact__*__v*.json"):
        d = json.loads(f.read_text())
        if d.get("result"): votes[d["id"]][d["vote"]] = d["result"]["claims"]
    for cid, v in votes.items():
        files = glob.glob(str(SC / f"jobs/{cid}/calls/*.json"))
        if not files: continue                                           # quarantined (incident 4b) calls are not scored
        call = json.loads(Path(files[0]).read_text()); ev = event_text(call); gates = call.get("gates") or {}; sh = (call.get("side") or {}).get("shadow_auditor") or {}
        glm = json.loads((OUT / f"glm__{cid}.json").read_text()).get("result") or {}
        if not gates and sh.get("usable") is not False: ds, by = glm.get("defects") or [], "glm"          # kept call: claims are GLM's
        elif sh.get("usable") is False and not gates: ds, by = sh.get("defects") or [], "deepseek"          # failed by shadow only: claims are the shadow's
        else: continue
        seen = set(); cl = []
        for d in ds:
            cl.append(d)
        for i, d in enumerate(cl):
            r = majority(v, i)
            if r is not None: out.append({"call": cid, "by": [by], "real": r, "b0": b0(d, ev), "src": "screen"})
    return out


def summ(rows: list[dict]) -> dict:
    n = len(rows); real = sum(r["real"] for r in rows); sv = [r for r in rows if r["b0"]]; dr = [r for r in rows if not r["b0"]]
    p = lambda x: round(sum(r["real"] for r in x) / len(x), 3) if x else None
    return {"claims": n, "real": real, "survive_b0": len(sv), "dropped": len(dr), "precision_all": p(rows), "precision_survivors": p(sv), "precision_dropped": p(dr), "real_kept_by_b0": sum(r["real"] for r in sv), "real_lost_by_b0": sum(r["real"] for r in dr)}


def main() -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src")); sys.path.insert(0, str(Path(__file__).resolve().parent))
    rows = rows_filter1() + rows_screen(); res = {"pooled": summ(rows)}
    for j in ("opus", "deepseek", "glm"):
        x = [r for r in rows if j in r["by"]]
        if x: res[f"claims_by_{j}"] = summ(x)
    for s in ("filter1", "screen"): res[f"source_{s}"] = summ([r for r in rows if r["src"] == s])
    print(json.dumps(res, indent=1)); return 0


if __name__ == "__main__":
    sys.exit(main())
