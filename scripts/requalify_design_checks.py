"""v1.2 step 3a (2026-11-25): qualify points that had no check, using checks written WITH the design (design-check/1) or by the
invocation rule (invocation-rule/1), without re-running discovery. Per stored, gate-eligible call: the stored discovery entry,
source gate and segment quarantine are reused as they are; only the new proposals go through deterministic verification
(+ check-lint/1) and mutation qualification (harden/4, unchanged). Nothing stored is modified; output goes to <call>/downstream_v12dc/.
Usage: ZEN_SPEND_CAP_USD=.. ZEN_BUDGET_LEDGER_DIRS=.. requalify_design_checks.py <out_index.json> <call_dir> [<call_dir> ...]"""
import asyncio, glob, json, os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.simulation import profiles as _P
os.environ.update({**_P.V1, "ZEN_DESIGN_CHECKS": "1", "ZEN_CHECK_LINT": "1", "ZEN_INVOKE_RULE": "1", "ZEN_MUTATION_MODE": "split", "ZEN_JUDGE_MODE": "per_item",
                   "ZEN_DISCOVERY_VERSION": "discovery/2"})
from zen.providers import governor
if not governor.enabled():
    sys.exit("refusing to run: ZEN_SPEND_CAP_USD and ZEN_BUDGET_LEDGER_DIRS must be set")


def latest_downstream(d: Path):
    best = None
    for name in ("downstream_d1", "downstream_judge1", "downstream"):
        f = next(iter(sorted((d / name).glob("*__downstream.json"))), None) if (d / name).exists() else None
        if f is not None:
            x = json.loads(f.read_text())
            if x.get("source_gate", {}).get("eligible"):
                return name, f, x
            best = best or (name, f, x)
    return best


async def one(d: Path) -> dict:
    from zen.evaluation import discovery as D
    from zen.evaluation.harden import harden_entry
    from zen.evaluation.identity import checkpoint_for, item_key
    from zen.evaluation.invocation_rule import check_for, due_points
    from zen.providers.base import make_client
    from zen.schemas.trace import Trace
    from zen.simulation.audit import segment_allows
    from zen.simulation.privacy import PrivacyGuardClient, allowed_from
    from zen.simulation.situation import build, load, situations_dir
    f = next(d.glob("*__C__a1.json")); rec = json.loads(f.read_text())
    ld = latest_downstream(d)
    if not ld or not ld[2]["source_gate"].get("eligible"):
        return {"call": d.name, "skipped": "not gate-eligible"}
    name, df, x = ld; entry = x["discovery"]; seg = x["source_gate"].get("segment")
    sit = load(situations_dir() / f"{rec['situation_id']}.yaml"); w = build(sit); t = Trace.model_validate(rec["trace"])
    cs = D.candidates(t)
    assessed = [a for a in entry.get("assessments") or [] if a.get("decided_by") == "code:designed"]
    pts = due_points(rec["trace"]["events"], rec["trace"].get("agent_system_prompt") or "", rec["trace"].get("tools") or [])
    D.POINT_CHECKS[t.trace_id] = {(p["boundary"], "A05.S02"): check_for(p) for p in pts}
    assessed += [{"boundary_event_id": p["boundary"], "sub_axis_id": "A05.S02", "decided_by": "code:designed", "source": "invocation-rule/1"} for p in pts]
    sl = [{"boundary_event_id": a["boundary_event_id"], "sub_axis_id": a["sub_axis_id"]} for a in assessed]
    have = list(entry.get("proposed") or [])
    props = [p for p in D.design_check_proposals(t, assessed, have, sl) if p["sub_axis_id"] not in set(os.environ.get("ZEN_SKIP_SUB_AXES", "").split(","))]
    ok, bad = [], []
    for p in props:
        pr = D.verify_proposal(t, cs, p)
        (bad if pr else ok).append({**p, "problems": pr})
    out = Path(os.environ["ZEN_V12_OUT"]) / "requal" / d.name; out.mkdir(parents=True, exist_ok=True)
    res = {"call": d.name, "from": name, "designed_without_check": len([a for a in assessed if a.get("source") != "invocation-rule/1"]),
           "rule_points": len(pts), "proposals": len(props), "verified": len(ok), "rejected_by_verification": [(p["sub_axis_id"], p["problems"][:2]) for p in bad]}
    if not ok or os.environ.get("ZEN_DRY") == "1":
        res["verified_points"] = [(p["sub_axis_id"], p["boundary_event_id"], p.get("check_source")) for p in ok]
        (out / "RESULT.json").write_text(json.dumps(res, ensure_ascii=False, indent=1)); return res
    allowed = allowed_from(w.initial_state) | set(sit.synthetic_identifiers); plog = []
    g = lambda prof: PrivacyGuardClient(make_client(prof, ledger_path=out / "api_ledger.jsonl", cache=False), allowed, plog)
    hard = await harden_entry(t, w, {"verified": [{k: v for k, v in p.items() if k != "problems"} for p in ok]},
                              g("litellm-sonnet"), g("litellm-gemini-3.7-flash"), g("litellm-gemini-3.7-flash"))
    order = [e.id for e in t.events]; items = []
    for p in hard.get("verified", []):
        if seg is not None and not segment_allows(seg, order, p["boundary_event_id"]):
            continue
        q = p.get("qualification") or {}; c = checkpoint_for(t, w, p)
        if c is not None and q.get("item_key") == item_key(c, {**p, "opportunity_id": q.get("opportunity_id")}):
            full = c.model_copy(update={"checkpoint_id": f"{t.trace_id}-{q['opportunity_id']}",
                                        "hidden": c.hidden.model_copy(update={"qualification": {**q, "export_item_key": q["item_key"], "check_source": p.get("check_source")}})})
            items.append({"checkpoint_id": full.checkpoint_id, "sub_axis_id": p["sub_axis_id"], "boundary": p["boundary_event_id"], "check_source": p.get("check_source")})
            with open(out / "qualified_checkpoints.jsonl", "a", encoding="utf-8") as fh:
                fh.write(full.model_dump_json() + "\n")
    res.update({"qualified": items, "mutation_log": [{"sub_axis": m["sub_axis"], "boundary": m["boundary"], "status": m["status"]} for m in hard.get("mutation_log", [])]})
    (out / "RESULT.json").write_text(json.dumps({**res, "hardened": hard}, ensure_ascii=False, indent=1, default=str))
    return res


async def main():
    sem = asyncio.Semaphore(4)
    async def lim(d):
        async with sem:
            try: return await one(Path(d))
            except Exception as e:  # noqa: BLE001
                return {"call": Path(d).name, "error": f"{type(e).__name__}: {e}"[:300]}
    res = await asyncio.gather(*(lim(d) for d in sys.argv[2:]))
    Path(sys.argv[1]).write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    for r in res: print(r.get("call"), r.get("error") or r.get("skipped") or (r.get("proposals"), r.get("verified"), len(r.get("qualified", []))), flush=True)
    print("SPENT", round(governor.spent(), 4), "of", os.environ["ZEN_SPEND_CAP_USD"], flush=True)

asyncio.run(main())
