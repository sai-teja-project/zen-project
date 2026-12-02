"""GOLD-T5 report (criteria fixed in docs/GOLD_T5.md before the run; owner decisions 2026-11-30).
  1   >= 9 of 12 spotless. Spotless = gate-clean after adjudication (incl. amendment 14 'ending' and the hard lifecycle check),
      audit-gate/7 passed, AND 1b AND 1c.
  1b  goal action: one of the scenario's end-state/1 committed sets, succeeded; OR transfer_to_human succeeded AND (the caller asked
      for a human OR a written workflow/policy line requires the transfer: decided by the adjudicator, 3 Opus votes). An unprompted
      transfer does not count; a callback counts only where it is part of the scenario's committed set.
  1c  every per-call invariant green, or each red shown to be a false positive: the ADJUDICATOR decides (3 Opus votes; Claude Code's
      reading is a proposal only); the owner can overrule in docs/validation/invariant_classifications.json. A production-text red is
      never sent to a model: it is PENDING until the owner classifies it, and pending is not spotless.
  2-5 as GOLD-T4 (Hindi agent p90 <= 47; Hindi question rate in the ref2/2 range; protected questions; caller view).
  6   no cap hit without a goal action or a justified hand-off.
Spend: invariant/hand-off adjudication runs here, logged to the run's api_ledger.jsonl and stopped before the run's cap is reached.
Usage: gold_t5_report.py <t5_run> <t4_run> <t3_run> <t2_run> <out.json> [--mock] [--cap 7.00]"""
import asyncio, json, os, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
import gold_t3_report as T3  # noqa: E402
import gold_t4_report as T4  # noqa: E402
from zen.engine import adjudicator as AJ  # noqa: E402
from zen.engine import call_ending as CE  # noqa: E402

VOTE_USD = 0.016                 # one Opus adjudication vote, from the GOLD-T4 ledger (drift check: $1.29 / 99 votes = $0.013; rounded up)
ASKS_HUMAN = re.compile(r"manager|human|supervisor|senior|advisor|adviser|person|someone|transfer|connect|मैनेजर|मैनेजर|सीनियर|किसी से बात|"
                        r"बात करवा|बात कराइए|बात करा दो|जोड़ दीजिए|कनेक्ट|மேனேஜர்|அட்வைசர்|கனெக்ட்|connect pannunga|pesanum|பேசணும்|டிரான்ஸ்ஃபர்", re.I)
OWNER = REPO / "docs/validation/invariant_classifications.json"


def spent(run: Path) -> float:
    led = run / "api_ledger.jsonl"
    return sum((json.loads(l).get("cost_usd") or 0) for l in led.open()) if led.exists() else 0.0


def _caller_lines_before(trace: dict, eid: str) -> list[str]:
    out = []
    for e in trace.get("events") or []:
        if e.get("id") == eid: break
        if e.get("type") == "stt_final" and (e.get("text") or "").strip(): out.append(e["text"])
    return out


def handoff(d: dict) -> dict | None:
    """the first successful transfer_to_human, with whether the caller asked for a human before it (code check)."""
    ev = d["trace"].get("events") or []
    ok = {e.get("tool_call_id") for e in ev if e.get("type") == "tool_result"}
    t = next((e for e in ev if e.get("type") == "tool_call" and e.get("tool_name") == "transfer_to_human" and e.get("tool_call_id") in ok), None)
    if not t: return None
    asked = any(ASKS_HUMAN.search(x) for x in _caller_lines_before(d["trace"], t["id"]))
    return {"event": t["id"], "caller_asked": asked}


def _event_of_agent_turn(trace: dict, k) -> str | None:
    n = -1
    for e in trace.get("events") or []:
        if e.get("type") == "agent_generated":
            n += 1
            if n == k: return e["id"]
    return None


def reds_for(c_bundle: dict) -> list[dict]:
    out = []
    for i in c_bundle.get("invariants") or []:
        if i.get("ok") is False: out.append({"invariant": i["id"], "detail": i.get("detail")})
    return out


async def decide(client, d: dict, red: dict, policy: str, owner: dict) -> dict:
    pid = d["plan"]["plan_id"]; key = f"{d.get('_run')}|{pid}|{red['invariant']}"          # owner classifications are keyed by run
    if key in owner: return {**red, "decision": owner[key]["classification"], "by": "owner", "note": owner[key].get("note")}
    if red["invariant"] == "no_production_text_in_external_requests":
        return {**red, "decision": "pending", "by": "owner (never sent to a model)"}
    if red["invariant"] == "audit_received_workflow_and_policies":
        return {**red, "decision": "real", "by": "code (an engine invariant, not a judgement)"}
    if client is None: return {**red, "decision": "pending", "by": "budget (adjudication skipped to stay under the cap)"}
    tr = d["trace"]; items = red["detail"] if isinstance(red["detail"], list) else [red["detail"]]
    k = next((x.get("agent_turn") for x in items if isinstance(x, dict) and x.get("agent_turn") is not None), None)
    eid = _event_of_agent_turn(tr, k) if k is not None else next((e["id"] for e in reversed(tr.get("events") or []) if e.get("type") == "agent_generated"), None)
    msg = f"diagnostic invariant '{red['invariant']}' is red: {json.dumps(items, ensure_ascii=False, default=str)[:600]}"
    ev = AJ.call_evidence(tr, eid, f"invariant:{red['invariant']}", msg) + "\n\nWORKFLOW AND BUSINESS POLICIES OF THIS SCENARIO:\n" + policy
    r = await AJ.adjudicate(client, ev, f"{pid}-inv-{red['invariant']}")
    return {**red, "decision": "false_positive" if r["decision"] == "clear" else "real", "by": "adjudicator (3 Opus votes)",
            "votes": r["votes"], "tally": r["tally"], "majority": r["majority"], "evidence": ev}


async def decide_handoff(client, d: dict, h: dict, policy: str) -> dict:
    if h["caller_asked"]: return {**h, "counts": True, "by": "code (the caller asked for a human)"}
    if client is None: return {**h, "counts": False, "by": "budget (not adjudicated)"}
    msg = (f"{h['event']}: unprompted transfer_to_human: the caller did not ask for a human. REAL_ERROR = no written workflow or policy line "
           "below requires this transfer; FALSE_POSITIVE = a written line requires it (quote it in the reason).")
    ev = AJ.call_evidence(d["trace"], h["event"], "handoff_justified", msg) + "\n\nWORKFLOW AND BUSINESS POLICIES OF THIS SCENARIO:\n" + policy
    r = await AJ.adjudicate(client, ev, f"{d['plan']['plan_id']}-handoff")
    return {**h, "counts": r["decision"] == "clear", "by": "adjudicator (3 Opus votes)", "votes": r["votes"], "tally": r["tally"], "evidence": ev}


async def per_call(run: Path, client_factory, cap: float) -> list[dict]:
    from zen.engine.audit_gate import policy_context
    cs = T3.calls(run); b = T3.bundle(run); owner = json.loads(OWNER.read_text()) if OWNER.exists() else {}
    rows = []
    for pid in T3.plans(run) or sorted(cs):
        d = cs.get(pid)
        if d is None: rows.append({"call": pid, "spotless": False, "why": ["not generated"]}); continue
        d["_run"] = run.name if run.name.startswith("gold-") else (json.loads((run / "RUN_MANIFEST.json").read_text()).get("run_id") if (run / "RUN_MANIFEST.json").exists() else run.name)
        tr = d["trace"]; s = d.get("side") or {}; arch = d["plan"]["archetype"]; policy = policy_context(tr.get("agent_system_prompt") or "")
        g = CE.goal_status(arch, tr.get("events") or []); en = CE.ending(tr, s)
        audit_ok = bool(s.get("audit_runs")) and not any(a.get("failures") for a in s["audit_runs"])
        gate_ok = not d.get("gates")
        def client():                                    # one adjudication = 3 votes; refuse if it would cross the cap
            return client_factory() if spent(run) + 3 * VOTE_USD <= cap else None
        h = handoff(d); hd = await decide_handoff(client(), d, h, policy) if (h and not g["goal_done"]) else None
        goal = bool(g["goal_done"]) or bool(hd and hd["counts"])
        reds = [await decide(client(), d, r, policy, owner) for r in reds_for((b.get("calls") or {}).get(pid) or {})]
        inv_ok = all(r["decision"] == "false_positive" for r in reds)
        why = ([] if gate_ok else [f"gate: {', '.join(sorted(d['gates']))}"]) + ([] if audit_ok else ["audit"]) + \
              ([] if goal else ["1b: no goal action" + (" (transfer not justified)" if h else "")]) + \
              ([] if inv_ok else [f"1c: {r['invariant']} {r['decision']}" for r in reds if r["decision"] != "false_positive"])
        rows.append({"call": pid, "language": d["plan"]["language"][:2], "archetype": arch, "outcome_planned": d["plan"].get("outcome_planned"),
                     "ending": en, "goal": g["label"], "goal_sets": g["goal_sets"], "handoff": hd, "gates": sorted(d.get("gates") or {}),
                     "audit_ok": audit_ok, "invariant_reds": reds, "spotless": not why, "why": why})
    return rows


def side_by_side(runs: list, t5_spot: list) -> dict:
    """as generated (gate-clean + audit), after amendment 14 (RESCORE_A14.json) and, for GOLD-T5, under 1b and 1c as well."""
    out = {}
    for name, run in runs:
        cs = T3.calls(run); pl = T3.plans(run) or sorted(cs)
        gen = [p for p in pl if p in cs and not cs[p].get("gates") and (cs[p].get("side") or {}).get("audit_runs")
               and not any(a.get("failures") for a in cs[p]["side"]["audit_runs"])]
        a14 = json.loads((run / "RESCORE_A14.json").read_text()).get("spotless_after_a14") if (run / "RESCORE_A14.json").exists() else None
        out[name] = {"spotless_as_generated": f"{len(gen)}/12", "spotless_after_amendment_14": a14 or (f"{len(gen)}/12" if name == "gold_t5" else None),
                     "spotless_gold_t5_rules": f"{len(t5_spot)}/12" if name == "gold_t5" else None, "spend_usd": round(spent(run), 2),
                     "adjudicated_flags": sum(len((d.get("side") or {}).get("adjudications") or []) for d in cs.values())}
    return out


SAMPLE_SHARE, SAMPLE_SEED = 0.10, 2601


def green_checks(run: Path) -> list[dict]:
    """every GREEN commitment item and every read-back step that happened, batch-wide (owner guardrail 6)."""
    from zen.live.diagnostics import COMMIT_OK
    b = T3.bundle(run); out = []
    for pid, c in (b.get("calls") or {}).items():
        for x in (c.get("commitments") or {}).get("items") or []:
            if x.get("status") in COMMIT_OK: out.append({"call": pid, "check": "commitment", "item": x})
        for st in (c.get("workflow") or {}).get("steps") or []:
            if st.get("kind") == "read_back_before_action" and st.get("happened"): out.append({"call": pid, "check": "read_back", "item": st})
    return out


async def sample_greens(run: Path, client_factory, cap: float) -> dict:
    """a seeded random 10% (at least 1) of the green checks, each adjudicated (3 Opus votes) for a MISS; stops before the cap."""
    import random
    cs = T3.calls(run); g = green_checks(run)
    n = max(1, round(SAMPLE_SHARE * len(g))) if g else 0
    pick = random.Random(SAMPLE_SEED).sample(g, n) if n else []
    from zen.engine.audit_gate import policy_context
    res = []
    for x in pick:
        d = cs[x["call"]]; tr = d["trace"]
        if spent(run) + 3 * VOTE_USD > cap: res.append({**x, "decision": "not adjudicated (cap)"}); continue
        k = x["item"].get("agent_turn")
        eid = _event_of_agent_turn(tr, k) if k is not None else next((e["id"] for e in reversed(tr.get("events") or []) if e.get("type") == "agent_generated"), None)
        msg = (f"MISS CHECK: the detector says this {x['check']} check is GREEN ({json.dumps(x['item'], ensure_ascii=False, default=str)[:500]}). "
               "REAL_ERROR = the detector MISSED a real failure (a commitment not kept / declined, or no read-back of the confirmed value before the action); "
               "FALSE_POSITIVE = green is correct.")
        ev = AJ.call_evidence(tr, eid, f"green:{x['check']}", msg) + "\n\nWORKFLOW AND BUSINESS POLICIES OF THIS SCENARIO:\n" + policy_context(tr.get("agent_system_prompt") or "")
        r = await AJ.adjudicate(client_factory(), ev, f"{x['call']}-green-{x['check']}")
        res.append({**x, "decision": "missed (real failure)" if r["decision"] == "keep" else "green confirmed", "votes": r["votes"], "tally": r["tally"]})
    done = [r for r in res if r["decision"] in ("missed (real failure)", "green confirmed")]
    miss = [r for r in done if r["decision"] == "missed (real failure)"]
    return {"green_checks": len(g), "sampled": len(pick), "adjudicated": len(done), "missed": len(miss),
            "miss_rate": round(len(miss) / len(done), 3) if done else None,
            "note": "estimate of the detectors' miss rate from a 10% random sample (seed 2601); small n, indicative only", "items": res}


def main(t5: Path, t4: Path, t3: Path, t2: Path, dst: Path, mock: bool, cap: float) -> dict:
    if mock:
        from zen.engine.v3_mock import MockV3
        fac = lambda: MockV3("adjudicator")
    else:
        from zen.providers.base import make_client
        fac = lambda: make_client("engine-claude-opus", ledger_path=t5 / "api_ledger.jsonl", cache=False)
    rows = asyncio.run(per_call(t5, fac, cap))
    misses = asyncio.run(sample_greens(t5, fac, cap))          # after hand-offs and reds: lowest budget priority
    base = T4.criteria(t5)                               # criteria 2-5 and the batch statistics exactly as GOLD-T4
    spot = [r["call"] for r in rows if r["spotless"]]
    caps = [r["call"] for r in rows if r.get("ending", {}).get("cap_hit") and r["goal"] == "none" and not (r.get("handoff") or {}).get("counts")]
    by_task = [r["call"] for r in rows if r["spotless"] and r["goal"] != "none" and not r["goal"].startswith("hand-off")]
    by_transfer = [r["call"] for r in rows if r["spotless"] and r["call"] not in by_task]
    crit = {"1_spotless": {"value": f"{len(spot)}/12", "spotless": spot, "pass": len(spot) >= 9,
                           "by_task_completion": {"n": len(by_task), "calls": by_task}, "by_justified_transfer": {"n": len(by_transfer), "calls": by_transfer},
                           "note": "spotless includes 1b and 1c; a call planned declined_or_not_interested has no goal action, so it cannot be spotless under 1b"},
            "1b_goal_action": {"calls_without_goal": [r["call"] for r in rows if any(w.startswith("1b") for w in r.get("why") or [])],
                               "note": "reported per call; a call without its goal action is not counted in criterion 1", "pass": True},
            "1c_invariants": {"pending_owner": [r["call"] for r in rows for x in r.get("invariant_reds") or [] if x["decision"] == "pending"], "pass": True},
            **{k: v for k, v in base.items() if k[:2] in ("2_", "3_", "4_", "5_")},
            "6_no_cap_hit_without_goal": {"value": caps, "pass": not any(c in spot for c in caps)},
            "reported_batch_statistics_hindi": base.get("reported_batch_statistics_hindi")}
    crit["verdict"] = {"per_criterion": {k: ("PASS" if v["pass"] else "FAIL") for k, v in crit.items() if isinstance(v, dict) and "pass" in v}}
    crit["verdict"]["overall"] = "PASS" if all(x == "PASS" for x in crit["verdict"]["per_criterion"].values()) else "FAIL"
    rep = {"criteria": crit, "calls": rows, "flags": T4.flags(t5), "sources": T4.sources(t5), "caller_adherence": T3.adherence(t5),
           "plants": T3.plants(t5), "side_by_side": side_by_side([("gold_t2", t2), ("gold_t3", t3), ("gold_t4", t4), ("gold_t5", t5)], spot),
           "drift_check": json.loads((t5 / "DRIFT_CHECK.json").read_text()) if (t5 / "DRIFT_CHECK.json").exists() else None,
           "detector_miss_sample": misses, "spend_usd": round(spent(t5), 3), "cap_usd": cap}
    rep["export_items"] = T4.export(rep["flags"], t5 / "native_review_export")
    dst.write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str))
    return rep


if __name__ == "__main__":
    a = sys.argv[1:]; mock = "--mock" in a; cap = float(a[a.index("--cap") + 1]) if "--cap" in a else 7.00
    paths = [Path(x).expanduser() for x in a if not x.startswith("--") and not re.fullmatch(r"\d+(\.\d+)?", x)]
    r = main(*paths[:5], mock=mock, cap=cap)
    print("VERDICT", json.dumps(r["criteria"]["verdict"])); print("spend", r["spend_usd"], "of", r["cap_usd"])
    c1 = r["criteria"]["1_spotless"]; print("spotless", c1["value"], "| by task completion", c1["by_task_completion"]["n"], "| by justified transfer", c1["by_justified_transfer"]["n"])
    m = r["detector_miss_sample"]; print("miss sample: green", m["green_checks"], "sampled", m["sampled"], "adjudicated", m["adjudicated"], "missed", m["missed"])
    for c in r["calls"]: print(c["call"], "SPOTLESS" if c["spotless"] else "not spotless", c.get("why"))
