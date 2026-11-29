"""Completion-only replay on STORED traces (proposal-completion/1 evidence, owner-approved 2026-11-23, hard cap $4).
The stored first-pass discovery result (assessments, opportunities, shortlist) is reused exactly; only the completion
stage runs. Completed proposals pass the unchanged deterministic verification (verify_proposal + reference passes),
mutation qualification (harden_entry) and the STORED source-eligibility gate, then the same export path as
measure_downstream (checkpoint_for + item identity). Nothing in the original run folders or manifests is modified.
Every outcome is classified explicitly; a failure is never counted as "no opportunities". No retries beyond the
provider client's own transport retries (recorded in the ledger). Usage:
  completion_replay.py <out_dir> <cap_usd> <downstream_dir> [<downstream_dir> ...]"""
import asyncio, glob, json, sys
from pathlib import Path

OUT = Path(sys.argv[1]); CAP = float(sys.argv[2]); DIRS = [Path(x) for x in sys.argv[3:]]
DS = OUT / "downstream"; DS.mkdir(parents=True, exist_ok=True); LED = DS / "api_ledger.jsonl"
EST_COMPLETION, EST_PER_MUTATION = 0.15, 0.20          # conservative reserves checked BEFORE each request group


def spent() -> float:
    if not LED.exists():
        return 0.0
    return sum((json.loads(l).get("cost_usd") or 0) for l in LED.read_text().splitlines() if l.strip())


async def main():
    from zen import orchestrator as O
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from run_discovery import reference_passes
    from zen.checkpoints.extract import LeakageError
    from zen.evaluation.discovery import COMPLETION_VERSION, build_completion_prompt, candidates, completion_pairs, verify_proposal
    from zen.evaluation.harden import harden_entry
    from zen.evaluation.identity import checkpoint_for, item_key
    from zen.providers.base import make_client
    from zen.schemas.trace import Trace
    from zen.simulation.privacy import PrivacyGuardClient, allowed_from
    from zen.simulation.situation import build, load, situations_dir
    rows, budget_stop = [], None
    for d in DIRS:
        for f in sorted(glob.glob(str(d / "*__downstream.json"))):
            ds = json.loads(Path(f).read_text()); disc = ds.get("discovery") or {}
            rec = json.loads(Path(ds["record"]).read_text()); t = Trace.model_validate(rec["trace"])
            sit = load(situations_dir() / f"{rec['situation_id']}.yaml"); w = build(sit)
            allowed = allowed_from(w.initial_state) | set(sit.synthetic_identifiers)
            g = lambda p: PrivacyGuardClient(make_client(p, ledger_path=LED, cache=False), allowed, [])
            gate = (ds.get("source_gate") or {}).get("eligible")
            row = {"record": Path(ds["record"]).name, "method": rec.get("method"), "trace_id": t.trace_id, "source_gate": gate,
                   "status": "ok", "gap": [], "completed": [], "retracted": [], "unresolved": [], "deterministically_verified": [],
                   "rejected_by_verification": [], "mutation_qualified": [], "rejected_by_mutation": [], "mutation_errors": [],
                   "exported": [], "export_failures": [], "errors": []}
            if not (disc.get("assessments") or disc.get("proposed") or disc.get("shortlist")):
                row["status"] = "first_pass_failed"       # e.g. the stored HTTP 503: unknown, never "zero opportunities"
                row["errors"].append("stored first-pass discovery has no result (transport failure recorded in the original ledger)")
                rows.append(row); continue
            gap = completion_pairs(disc.get("assessments", []), disc.get("proposed", []), disc.get("shortlist", []))
            row["gap"] = [[x["boundary_event_id"], x["sub_axis_id"]] for x in gap]
            if not gap:
                rows.append(row); continue
            cs = candidates(t); new = []; answered = set()
            for k in range(0, len(gap), 30):
                if spent() + EST_COMPLETION > CAP:
                    budget_stop = budget_stop or f"before completion of {row['record']}"; row["status"] = "budget_stop"; break
                ch = gap[k:k + 30]; ok_pairs = {(x["boundary_event_id"], x["sub_axis_id"]) for x in ch}
                try:
                    rc = await O._ask(g("litellm-gemini-3.7-flash"), build_completion_prompt(t, w, cs, ch), "discovery_completion",
                                      f"completion-replay|{row['record']}|c{k // 30}")
                except Exception as e:  # noqa: BLE001
                    row["errors"].append(f"completion transport/parse failure: {type(e).__name__}: {e}"[:240]); row["status"] = "completion_failed"; continue
                got = [p for p in rc.get("opportunities", []) if (p.get("boundary_event_id"), p.get("sub_axis_id")) in ok_pairs]
                new += [{**p, "proposal_completion": COMPLETION_VERSION} for p in got]
                answered |= {(p.get("boundary_event_id"), p.get("sub_axis_id")) for p in got}
                for a in rc.get("assessments", []):
                    pr = (a.get("boundary_event_id"), a.get("sub_axis_id"))
                    if pr in ok_pairs and a.get("measurable") is False and pr not in answered:
                        row["retracted"].append({"pair": list(pr), "reason": a.get("measurability_reason")}); answered.add(pr)
            row["completed"] = [[p["boundary_event_id"], p["sub_axis_id"]] for p in new]
            if row["status"] == "ok":
                row["unresolved"] = [list(p) for p in ((x["boundary_event_id"], x["sub_axis_id"]) for x in gap) if p not in answered]
            ver = []
            for p in new:
                probs = verify_proposal(t, cs, p) + reference_passes(t, p.get("boundary_event_id"), p.get("assertions") or [])
                if probs:
                    row["rejected_by_verification"].append({"pair": [p["boundary_event_id"], p["sub_axis_id"]], "problems": probs[:3]})
                else:
                    ver.append(p)
            row["deterministically_verified"] = [[p["boundary_event_id"], p["sub_axis_id"]] for p in ver]
            hard = {"verified": [], "rejected_by_mutation": []}
            if ver:
                if spent() + EST_PER_MUTATION * len(ver) > CAP:
                    budget_stop = budget_stop or f"before mutation qualification of {row['record']}"; row["status"] = "budget_stop"
                else:
                    hard = await harden_entry(t, w, {"verified": ver}, g("litellm-sonnet"), g("litellm-gemini-3.7-flash"), g("litellm-gemini-3.7-flash"))
            row["mutation_qualified"] = [[p["boundary_event_id"], p["sub_axis_id"]] for p in hard.get("verified", [])]
            for r in hard.get("rejected_by_mutation", []):
                (row["mutation_errors"] if r.get("status") == "mutation_error" else row["rejected_by_mutation"]).append(
                    {"pair": [r["opportunity"].get("boundary_event_id"), r["opportunity"].get("sub_axis_id")], "status": r.get("status"),
                     "error": r.get("error")})
            cps = []
            for p in ([] if not gate else hard.get("verified", [])):       # stored gate, unchanged
                q = p.get("qualification") or {}
                try:
                    c = checkpoint_for(t, w, p)
                except LeakageError as e:
                    row["export_failures"].append({"pair": [p["boundary_event_id"], p["sub_axis_id"]], "failure": f"leak_guard: {e}"[:200]}); continue
                except Exception as e:  # noqa: BLE001
                    row["export_failures"].append({"pair": [p["boundary_event_id"], p["sub_axis_id"]], "failure": f"extraction: {type(e).__name__}: {e}"[:200]}); continue
                if c is None or q.get("item_key") != item_key(c, {**p, "opportunity_id": q.get("opportunity_id")}):
                    row["export_failures"].append({"pair": [p["boundary_event_id"], p["sub_axis_id"]], "failure": "checkpoint/item identity mismatch"}); continue
                full = c.model_copy(update={"checkpoint_id": f"{t.trace_id}-{q['opportunity_id']}",
                                            "hidden": c.hidden.model_copy(update={"qualification": {**q, "export_item_key": q["item_key"], "proposal_completion": COMPLETION_VERSION}})})
                with open(DS / "qualified_checkpoints.jsonl", "a", encoding="utf-8") as fh:
                    fh.write(full.model_dump_json() + "\n")
                cps.append([p["boundary_event_id"], p["sub_axis_id"]])
            row["exported"] = cps
            (DS / f"{Path(f).stem.replace('__downstream', '')}__completion__downstream.json").write_text(json.dumps(
                {"record": ds["record"], "discovery": {"discovery_version": f"{disc.get('discovery_version') or 'discovery/2'}+{COMPLETION_VERSION}",
                                                       "completed": new}, "source_gate": ds.get("source_gate"), "hardened": hard, "row": row},
                ensure_ascii=False, indent=1, default=str))
            rows.append(row)
            print(json.dumps({"record": row["record"], "status": row["status"], **{k: len(row[k]) for k in ("gap", "completed", "retracted", "unresolved",
                  "deterministically_verified", "mutation_qualified", "exported", "export_failures")}, "spent": round(spent(), 3)}), flush=True)
    (OUT / "COMPLETION_REPLAY.json").write_text(json.dumps({"cap_usd": CAP, "spent_usd": round(spent(), 4), "budget_stop": budget_stop,
                                                           "version": COMPLETION_VERSION, "rows": rows}, indent=1, ensure_ascii=False, default=str))
    print("SPENT", round(spent(), 4), "BUDGET_STOP", budget_stop, flush=True)

asyncio.run(main())
