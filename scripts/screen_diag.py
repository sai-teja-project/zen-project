"""Screening diagnostic bundle (owner 2026-12-01; ₹0, stored data only). Re-run after every screening phase.

Writes <out>/DIAG.md, diag.json and calls/<job>.{md,json}. Numbers are computed from api_ledger.jsonl, live/events.jsonl, calls/*.json and
the pool state; nothing is estimated. Only SYNTHETIC generated call text is included, each string passed through the production-text guard.
Classification rules (taxonomy, suspects) are the builder's heuristics, printed in DIAG.md, not validated.
Usage: screen_diag.py [--run ~/zen_experiments/screen-s1] [--out ~/zen_experiments/screening/diag] [--phase "phase 1"]"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import statistics
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
INR = 100.0
ROLE_OF = {"v3_agent": "agent", "v3_caller": "caller", "v3_tighten": "tightener", "storyline_planner": "planner", "adjudicate": "adjudicator", "audit_gate": "auditor", "canary": "model_check"}
VOID_PATTERNS = ("is not a pickup line", "does not follow the pickup line")
CFG_KEYS = ("provider", "model", "location", "family", "thinking_level", "thinking_level_by_stage", "thinking_dynamic", "allow_minimal", "reasoning_budget", "reasoning_always", "pricing", "expect")
REF = REPO / "registries/linguistic/production_aggregates/ref2_reference_v2.json"
CLASSIFICATION = {
    "pipeline": "void calls (opening gate rejected the engine's own pickup line); engine/provider failures; gate 'opening' on a pickup line",
    "caller": "caller attempts rejected by the caller guard; gate failures attributed to a caller turn",
    "agent": "gates ending, preconditions, validator codes about the agent's tool use or claims, audit findings (the auditor's own attribution is not parsed), per-turn gate rejections of agent drafts",
    "gate_false_positive": "a flag the adjudicator cleared by majority",
    "world_data": "placeholder or ungrounded record values, number/normaliser issues, world or locale assertions"}


def jl(p: Path) -> list[dict]:
    out = []
    if p.exists():
        for l in p.read_text().splitlines():
            try: out.append(json.loads(l))
            except json.JSONDecodeError: pass
    return out


def J(p: Path):
    return json.loads(p.read_text()) if p.exists() else None


class Guard:
    """production-text guard on every string that enters the bundle."""
    def __init__(self):
        from zen.privacy.prod_index import index
        self.ix = index(); self.hits = 0

    def __call__(self, t):
        if not isinstance(t, str) or not t: return t
        if self.ix.guard_hits(t):
            self.hits += 1; return "[withheld: matches a production-derived string]"
        return t


def pct(xs, q):
    xs = sorted(xs); return round(xs[min(len(xs) - 1, int(q * len(xs)))], 3) if xs else None


def speech(trace: dict) -> list[dict]:
    """speech turns in order: {n, who, id, text (as generated), heard (caller, after STT)}."""
    ev = trace.get("events") or []; heard = {}
    for e in ev:
        if e.get("type") == "stt_final": heard[e.get("turn_ref") or e.get("customer_speech_id") or e.get("id")] = e.get("text")
    out = []; stt = [e.get("text") for e in ev if e.get("type") == "stt_final"]; k = 0
    for e in ev:
        if e.get("type") == "agent_generated" and (e.get("raw_text") or "").strip():
            out.append({"n": len(out) + 1, "who": "agent", "id": e.get("id"), "text": (e.get("delivered_text") or e.get("raw_text") or "").replace("<end_call/>", "").strip(), "end_call": bool((e.get("annotations") or {}).get("end_call"))})
        elif e.get("type") == "customer_speech" and (e.get("reference_text") or e.get("text") or "").strip():
            out.append({"n": len(out) + 1, "who": "caller", "id": e.get("id"), "text": (e.get("reference_text") or e.get("text")).strip(), "heard": stt[k] if k < len(stt) else None}); k += 1
    return out


def category(gate: str, code: str | None, msg: str = "") -> str:
    if gate == "opening" and any(p in msg for p in VOID_PATTERNS): return "pipeline"
    if gate in ("completeness", "stt_channel", "runner_error", "realisation"): return "pipeline"
    if gate == "validator" and code and any(x in code for x in ("number", "spoken", "ungrounded", "placeholder", "record", "world", "locale", "currency")): return "world_data"
    if gate in ("per_turn_caller", "caller"): return "caller"
    return "agent"


def build(run: Path, out: Path, phase: str) -> dict:
    from zen.engine import call_ending as CE
    from zen.evaluation import ref2_metrics as M
    from zen.providers.base import load_profiles
    from zen.registries.domain import load_tools
    from zen.simulation import stt_profile as SP
    from zen.simulation.realism_gate import realised_outcome
    guard = Guard(); errors: list[str] = []
    st = J(run / "pool_state.json") or {"jobs": []}
    for extra in sorted(run.glob("*/pool_state.json")):
        sub = J(extra)
        for j in sub["jobs"]: j["dir"] = f"../{extra.parent.name}/jobs/{j['dir']}" if j.get("dir") else None
        st["jobs"] += sub["jobs"]
    profiles = load_profiles(); ref = J(REF)["reference"]; tools = load_tools("automotive")
    calls: dict[str, dict] = {}
    for j in st["jobs"]:
        if not j.get("dir"): continue
        d = (run / "jobs" / j["dir"]).resolve(); name = j["dir"].split("/")[-1]
        try:
            calls[name] = one_call(j, d, profiles, ref, tools, guard, CE, M, SP, realised_outcome)
        except Exception as e:  # noqa: BLE001
            errors.append(f"{name}: {type(e).__name__}: {e}"[:300])
    bundle = {"version": "screen-diag/1", "built_at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()), "phase": phase, "run": str(run).replace(str(Path.home()), "~"),
              "guard_withheld_strings": guard.hits, "build_errors": errors, "classification_rules": CLASSIFICATION, "calls": calls,
              "dropped_settings": {j["setting"]: (j.get("result") or {}) for j in st["jobs"] if j["status"] == "model_check_failed"},
              "judges": J(run / "JUDGES.json"), "grid": J(run / "GRID.json"), "pool": {k: v for k, v in st.items() if k != "jobs"}}
    bundle["provisional"] = any(c.get("provisional") for c in calls.values())
    bundle["ranking"] = ranking(calls)
    bundle["same_plan"] = same_plan(calls); bundle["aggregates"] = aggregates(calls, bundle["same_plan"]); bundle["open_questions"] = open_questions(bundle)
    return bundle


def one_call(job, d: Path, profiles, ref, tools, guard, CE, M, SP, realised_outcome) -> dict:
    cf = sorted((d / "calls").glob("*.json")); call = json.loads(cf[0].read_text()) if cf else None
    rows = jl(d / "api_ledger.jsonl"); ev = jl(d / "live/events.jsonl"); man = next((e["payload"] for e in ev if e.get("type") == "run_manifest"), {})
    name = d.name; plan = (call or {}).get("plan") or job["plan"]; lang = plan["language"]; tr = (call or {}).get("trace") or {}; side = (call or {}).get("side") or {}
    out: dict = {"job": name, "setting": job["setting"], "factor": job["factor"], "plan_id": plan["plan_id"], "source_plan": plan.get("source_plan"), "language": lang, "direction": plan.get("direction"),
                 "archetype": plan.get("archetype"), "job_status": job["status"], "attempt": job.get("attempt", 0), "dir": str(d).replace(str(Path.home()), "~")}
    # 1. configuration
    stages = collections.defaultdict(lambda: {"profiles": set(), "served": set(), "requests": 0})
    for r in rows:
        s = stages[ROLE_OF.get(r.get("stage"), r.get("stage"))]; s["profiles"].add(r.get("profile")); s["served"].add(r.get("served_model") or r.get("model")); s["requests"] += 1
    roles = {}
    for role, s in stages.items():
        p = sorted(x for x in s["profiles"] if x)
        roles[role] = {"profile": p, "served_model": sorted(x for x in s["served"] if x), "requests": s["requests"],
                       "config": [{k: profiles[x][k] for k in CFG_KEYS if k in profiles.get(x, {})} for x in p]}
        for c, x in zip(roles[role]["config"], p):                                   # the level actually used for this stage
            lv = (profiles.get(x, {}).get("thinking_level_by_stage") or {}).get(next((k for k, v in ROLE_OF.items() if v == role), role))
            c["thinking_for_this_stage"] = lv or profiles.get(x, {}).get("thinking_level") or (profiles.get(x, {}).get("reasoning_budget") or {}).get(next((k for k, v in ROLE_OF.items() if v == role), role), "provider default")
    roles["per_turn_gates"] = {"kind": "deterministic code (gate-suite) plus the end-of-call adjudicator; no other model", "gate_suite": man.get("gate_suite_version") or (J(d / "RUN_MANIFEST.json") or {}).get("gate_suite_version")}
    roles["judge"] = "none in generation (no blind check in this run)"
    m2 = J(d / "RUN_MANIFEST.json") or {}
    cfg = {"roles": {k: v for k, v in roles.items() if isinstance(v, dict) and "profile" in v}, "env_flags": man.get("env_flags"), "gate_suite": m2.get("gate_suite_version"), "args": {k: v for k, v in (man.get("args") or {}).items() if k not in ("out", "budget_dirs", "resume_plans", "run_id")}}
    out["config"] = {"hash": hashlib.sha256(json.dumps(cfg, sort_keys=True, default=str).encode()).hexdigest()[:16], "roles": roles, "seed": m2.get("seed"),
                     "situation_id": plan.get("situation_id"), "stt_profile": (side.get("stt_profile_state") or {}).get("profile"), "stt_profile_expected": SP.profile_for_plan(plan, lang),
                     "commit": man.get("git_commit"), "dirty_files": man.get("git_dirty_files"), "env_flags": man.get("env_flags"), "caller_realism": m2.get("caller_realism")}
    # 3. cost waterfall
    wf = collections.defaultdict(lambda: collections.Counter()); lat = collections.defaultdict(list); retry_usd = 0.0; retry_n = 0; errs = []
    for r in rows:
        role = ROLE_OF.get(r.get("stage"), r.get("stage")); w = wf[role]
        if r.get("error"): errs.append({"role": role, "status": r.get("status"), "error": (r.get("error") or "")[:120], "ref": r.get("ref")}); continue
        inp, ca, cw, o, rs = (r.get(k) or 0 for k in ("input_tokens", "cached_tokens", "cache_write_tokens", "output_tokens", "reasoning_tokens"))
        w["requests"] += 1; w["input_uncached"] += max(0, inp - ca - cw); w["cached"] += ca; w["cache_write"] += cw; w["output"] += max(0, o - rs); w["reasoning"] += rs; w["usd"] += r.get("cost_usd") or 0
        lat[role].append((r.get("latency_ms") or 0) / 1000)
        if re.search(r"-R\d+$", str(r.get("ref") or "")) or (r.get("retry_index") or 0) > 0: retry_usd += r.get("cost_usd") or 0; retry_n += 1
    tot = sum(w["usd"] for r_, w in wf.items() if r_ != "model_check")
    out["cost"] = {"usd": round(tot, 5), "inr": round(tot * INR, 3), "by_role": {r_: {**{k: int(v) if k != "usd" else round(v, 5) for k, v in w.items()}, "inr": round(w["usd"] * INR, 3),
                   "cache_hit_rate": round(w["cached"] / (w["input_uncached"] + w["cached"] + w["cache_write"]), 3) if (w["input_uncached"] + w["cached"] + w["cache_write"]) else 0.0,
                   "latency_s": {"sum": round(sum(lat[r_]), 1), "p50": pct(lat[r_], .5), "p90": pct(lat[r_], .9)}} for r_, w in wf.items()},
                   "retries": {"requests": retry_n, "usd": round(retry_usd, 5), "share": round(retry_usd / tot, 3) if tot else 0.0}, "provider_errors": errs}
    if not call: out.update({"verdict": job["status"], "note": "no call file (the job produced no call)"}); return out
    # 2. verdict, void
    gates = call.get("gates") or {}; issues = (call.get("validation") or {}).get("issues") or []
    msgs = " ".join(str(i.get("message")) for i in issues if i.get("code") == "opening_order")
    void = "opening" in gates and any(p in msgs for p in VOID_PATTERNS)
    first = None
    if gates:
        g0 = next(iter(gates)); first = {"gate": g0, "detail": [guard(str(x))[:240] for x in gates[g0][:3]]}
    out["verdict"] = {"status": "void" if void else ("gate-clean" if not gates else "failed"), "void": void, "void_reason": "pipeline defect: the opening gate rejected the engine's own pickup line" if void else None,
                      "gates": {g: [guard(str(x))[:300] for x in v] for g, v in gates.items()}, "first_failing_check": first,
                      "issues": [{"code": i.get("code"), "event_id": i.get("event_id"), "message": guard(str(i.get("message")))[:300]} for i in issues], "warnings": (call.get("validation") or {}).get("warnings")}
    sp = speech(tr); cturns = sum(1 for x in sp if x["who"] == "caller"); aturns = sum(1 for x in sp if x["who"] == "agent")
    rl = ref.get(lang[:2], {}).get("stats", {}); en = CE.ending(tr, side) if hasattr(CE, "ending") else {}
    out["turns"] = {"caller": cturns, "agent": aturns, "total": len(sp), "ref2_median": (rl.get("call_length_turns.median") or {}).get("value"), "ref2_p90": (rl.get("call_length_turns.p90") or {}).get("value"),
                    "ref2_slice": (rl.get("call_length_turns.median") or {}).get("source_slice")}
    last = sp[-1] if sp else {}
    out["ending"] = {"closing_turn": side.get("closing_turn"), "last_speaker": last.get("who"), "agent_end_call_marker": any(x.get("end_call") for x in sp), "call_ending": {k: v for k, v in (en or {}).items() if isinstance(v, (str, int, float, bool, list, dict))}}
    tl = CE.tool_outcomes(tr.get("events") or [])
    out["goal"] = {"tool_calls": tl, "goal_status": CE.goal_status(plan.get("archetype") or "", tr.get("events") or []) if tr else None}
    out["plan_fidelity"] = {"planned": plan.get("outcome_planned"), "realised": realised_outcome(tr, tools) if tr else None}
    out["plants"] = {"conditions": [c.get("condition") for c in plan.get("conditions") or []], "beats": [{k: b.get(k) for k in ("k", "kind", "plant", "done", "turn")} for b in side.get("beats") or []],
                     "dropped_beats": side.get("dropped_beats"), "dropped_unrealised": plan.get("dropped_unrealised")}
    out["checkpoint_realisation"] = "n/a: the v3 screening engine has no M-META checkpoint sets"
    dg = J(d / "diagnosis/diagnosis.json") or {}
    out["diagnose"] = {k: dg.get(k) for k in ("unplanned_stt_changes", "plants", "endings", "stutter") if k in dg} or {"keys": sorted(dg)[:12]}
    # realism and agent metrics against ref2
    turns2 = [("agent" if x["who"] == "agent" else "caller", x["text"] if x["who"] == "agent" else (x.get("heard") or x["text"])) for x in sp]
    f = M.features(turns2); agg = M.aggregate([f], 20)["stats"]
    def band(k):
        pv = rl.get(k) or {}; b = (pv.get("tolerance_ci95_x2") if not pv.get("use_in_pass_fail") and pv.get("tolerance_ci95_x2") else (pv.get("ci95_conservative") or pv.get("ci95")))
        v = (agg.get(k) or {}).get("value"); return {"value": v, "band": b, "production": pv.get("value"), "pass_fail_stat": bool(pv.get("use_in_pass_fail")), "slice": pv.get("source_slice"),
                                                       "position": None if v is None or not b else ("inside" if b[0] <= v <= b[1] else "above" if v > b[1] else "below")}
    caller_keys = [k for k in agg if k.startswith(("caller_words", "silence_rate", "self_correction", "partial_id", "stt_script_share"))]
    agent_keys = [k for k in agg if k.startswith(("agent_words.all", "question_ending", "unprompted_offer", "consent_back_to_back", "q_kind_rate.consent", "q_kind_rate.check_in"))]
    out["caller_realism"] = {k: band(k) for k in caller_keys}; out["agent_metrics"] = {k: band(k) for k in agent_keys}
    out["agent_metrics_counts"] = {"agent_turns": f["agent_turns"], "consent_asks": f["consent"], "offers": f["offers"], "offers_unprompted": f["offers_unprompted"], "consent_back_to_back": f["consent_b2b"], "question_endings": f["q_end"]}
    # script compliance per turn
    import stt_script_features as F
    mk, ln = F.markers(lang), F.loanwords_native(lang); cf, af = [], []
    for e in tr.get("events") or []:
        if e.get("type") == "stt_final": cf.append((e.get("id"), F.features(e.get("text") or "", lang, mk, ln)))
    viol = SP.caller_violations([x for _, x in cf], SP.profile_for_plan(plan, lang)); fails = []
    for x in sp:
        if x["who"] == "agent":
            v = SP.agent_turn_script(x["text"], lang)
            if v["verdict"] == "fail": fails.append({"turn": x["n"], "id": x["id"], "verdict": v["verdict"], "native_in_latin": v.get("native_in_latin"), "english_transliterated": v.get("english_transliterated"), "whole_reply_latin": v.get("whole_reply_latin"), "text": guard(x["text"])[:240]})
    out["script"] = {"caller_profile": out["config"]["stt_profile_expected"], "caller_violations": [{**v_, "event": cf[v_["turn"] - 1][0] if v_["turn"] - 1 < len(cf) else None} for v_ in viol], "agent_rule_failures": fails}
    out["number_and_world"] = {"unplanned_stt_changes": dg.get("unplanned_stt_changes") or dg.get("stt_changes"), "issues_by_code": dict(collections.Counter(i.get("code") for i in issues)),
                               "world_signature_ok": not any("world" in str(i.get("code")) for i in issues)}
    ts = [e["ts"] for e in ev if e.get("ts")]
    out["time"] = {"call_wall_s": round(max(ts) - min(ts), 1) if ts else None, "job_s": round((job.get("ended") or 0) - (job.get("started") or 0), 1) if job.get("ended") else None, "transport_retries": sum(1 for e in ev if e.get("type") == "transport_retry"), "provider_errors": errs}
    # 4. failing turns and retries
    by = {("agent", x["n"]): x for x in sp}; ag = [x for x in sp if x["who"] == "agent"]; cl = [x for x in sp if x["who"] == "caller"]
    def at(role, k):
        L = ag if role == "agent" else cl
        x = L[k - 1] if 1 <= k <= len(L) else None; prev = sp[x["n"] - 2] if x and x["n"] >= 2 else None
        return {"id": x["id"], "text": guard(x["text"])[:400], "preceding": {"who": prev["who"], "id": prev["id"], "text": guard(prev["text"])[:400]} if prev else None} if x else None
    fail: list[dict] = []; retries: list[dict] = []
    for a in side.get("turn_attempts") or []:
        role = a.get("role") or "agent"; k = a.get("turn")
        if a.get("gates"):
            for g in a["gates"] if isinstance(a["gates"], list) else [a["gates"]]:
                gname = g.get("gate") if isinstance(g, dict) else str(g)
                rec = {"kind": "gate_attempt", "role": role, "turn": k, "attempt_id": a.get("attempt_id"), "gate": gname, "rule": guard(json.dumps(g, ensure_ascii=False, default=str))[:300] if isinstance(g, dict) else gname,
                       "rejected_text": guard(a.get("text") or "")[:400], "final_turn": at(role, k), "resolution": "regenerated (the rejected draft was replaced)"}
                fail.append(rec); retries.append({"cause": f"agent:{gname}", "turn": k, "attempt_id": a.get("attempt_id")})
        else:
            rec = {"kind": "tightener_rewrite", "role": role, "turn": k, "attempt_id": a.get("attempt_id"), "gate": "length_tightener", "rule": a.get("reason"), "rejected_text": guard(a.get("text") or "")[:400],
                   "rewrite": guard(a.get("rewrite") or "")[:400], "resolution": f"tightener {a.get('tightener')}", "final_turn": at(role, k)}
            fail.append(rec); retries.append({"cause": "agent:tightener_rewrite", "turn": k, "attempt_id": a.get("rewrite_id")})
    for a in side.get("caller_attempts") or []:
        n = str(a.get("nudge") or ""); cause = "caller:answer_first" if n.startswith("Answer the agent") else "caller:early_end" if n.startswith("Do not end") else "caller:other"
        fail.append({"kind": "caller_guard", "role": "caller", "turn": a.get("turn"), "attempt_id": a.get("attempt_id"), "gate": cause, "rule": "caller-drift-guard", "rejected_text": guard(a.get("first") or "")[:400],
                     "resolution": "caller regenerated once with a nudge", "final_turn": at("caller", a.get("turn") or 0)}); retries.append({"cause": cause, "turn": a.get("turn"), "attempt_id": a.get("attempt_id")})
    adj = []
    for a in side.get("adjudications") or []:
        r_ = {"gate": a.get("gate"), "code": a.get("code"), "event": a.get("event"), "message": guard(str(a.get("message")))[:300], "tally": a.get("tally"), "majority": a.get("majority"), "decision": a.get("decision"),
              "votes": a.get("votes"), "evidence": guard(str(a.get("evidence")))[:900], "resolution": "flag cleared (majority: false positive)" if a.get("decision") == "clear" else "flag kept (the failure stands)"}
        adj.append(r_); fail.append({"kind": "adjudication_flag", "role": "adjudicator", "turn": a.get("event"), "gate": a.get("gate"), "rule": r_["message"], "evidence": r_["evidence"], "resolution": r_["resolution"], "votes": a.get("votes"), "tally": a.get("tally")})
    aud = []
    for ar in side.get("audit_runs") or []:
        for k, v in (ar.get("failures") or {}).items():
            for x in v if isinstance(v, list) else [v]:
                aud.append({"auditor": ar.get("auditor"), "turn": k, "finding": guard(str(x))[:400]})
                kk = int(k) if str(k).isdigit() else None
                fail.append({"kind": "audit_finding", "role": "auditor", "turn": k, "gate": "audit", "rule": guard(str(x))[:400], "final_turn": at("agent", kk) if kk else None, "resolution": "kept: the call fails the blocking audit"})
    for i in issues:
        if i.get("code") and i.get("code") != "opening_order" or i.get("code") == "opening_order":
            fail.append({"kind": "call_issue", "role": "gate", "turn": i.get("event_id"), "gate": i.get("code"), "rule": guard(str(i.get("message")))[:300], "resolution": "call-level failure" + (" (void: pipeline)" if void else "")})
    out["failures"] = fail; out["retries"] = {"count": len(retries), "items": retries, "by_cause": dict(collections.Counter(r["cause"] for r in retries)),
                                             "retries_by_gate": side.get("retries_by_gate"), "max_retries_per_turn": side.get("max_retries_per_turn")}
    out["adjudication"] = adj; out["audit_findings"] = aud
    out["transcript"] = [{"n": x["n"], "who": x["who"], "id": x["id"], "text": guard(x["text"]), **({"heard": guard(x.get("heard") or "")} if x["who"] == "caller" else {})} for x in sp]
    import screen_diag_ext as X                                                    # item 15 additions
    X.extend(out, call, rows, ev, profiles, guard, ref, out["config"]["commit"], out["config"].get("dirty_files"))
    return out


def first_failure(c: dict) -> str:
    v = c.get("verdict")
    if not isinstance(v, dict): return "-"
    f = v.get("first_failing_check") or {}
    ev = next((i for i in v.get("issues") or [] if i.get("event_id")), None)
    return (f.get("gate") or "-") + (f" @{ev['event_id']}" if ev else "")


def codes(c: dict) -> set[str]:
    v = c.get("verdict")
    if not isinstance(v, dict): return set()
    s = set()
    for g, items in (v.get("gates") or {}).items():
        if g == "validator": s |= {f"validator:{x}" for x in items}
        else: s.add(g)
    return s


def same_plan(calls: dict) -> dict:
    plans: dict = collections.defaultdict(list)
    for c in calls.values(): plans[c["plan_id"]].append(c)
    out = {}
    for pid, cs in plans.items():
        base = next((c for c in cs if c["setting"] == "baseline" and c.get("transcript")), None)
        rows = []
        for c in sorted(cs, key=lambda x: x["setting"]):
            div = None
            if base and c.get("transcript") and c is not base:
                for a, b in zip(base["transcript"], c["transcript"]):
                    if a["text"] != b["text"]: div = {"turn": a["n"], "who": a["who"], "baseline_id": a["id"], "this_id": b["id"]}; break
                else: div = {"turn": min(len(base["transcript"]), len(c["transcript"])) + 1, "note": "one transcript is a prefix of the other"}
            rows.append({"job": c["job"], "setting": c["setting"], "attempt": c["attempt"], "turns": (c.get("turns") or {}).get("total"), "caller_turns": (c.get("turns") or {}).get("caller"), "agent_turns": (c.get("turns") or {}).get("agent"),
                         "first_failure": first_failure(c), "verdict": (c.get("verdict") or {}).get("status") if isinstance(c.get("verdict"), dict) else c.get("verdict"), "void": (c.get("verdict") or {}).get("void") if isinstance(c.get("verdict"), dict) else False,
                         "usd": c["cost"]["usd"], "first_divergence_from_baseline": div})
        live = [c for c in cs if c.get("transcript")]; cs_codes = {c["job"]: codes(c) for c in live}
        shared = set.intersection(*cs_codes.values()) if len(cs_codes) > 1 else set()
        every = collections.Counter(x for s_ in cs_codes.values() for x in s_)
        unique = {x: next(j for j, s_ in cs_codes.items() if x in s_) for x, n in every.items() if n == 1 and len(cs_codes) > 1}
        out[pid] = {"language": cs[0]["language"], "rows": rows, "pipeline_suspects": sorted(shared), "pipeline_suspect_note": "failure present in EVERY setting's call of this plan" if shared else None,
                    "model_suspects": [{"failure": x, "only_in": j} for x, j in sorted(unique.items())], "settings": len(cs_codes)}
    return out


def aggregates(calls: dict, sp_: dict) -> dict:
    cs = [c for c in calls.values() if isinstance(c.get("verdict"), dict)]
    tax = collections.Counter(); retry = collections.Counter(); comp = collections.defaultdict(lambda: collections.defaultdict(list))
    for c in cs:
        v = c["verdict"]
        if v["void"]: tax[("pipeline", c["setting"], c["language"])] += 1; continue
        for g, items in v["gates"].items():
            for x in items[:1] if g != "validator" else items:
                cat = "pipeline" if (g == "ending" and (c.get("turn_budget") or {}).get("FLAG_cap_hit_with_goal_pending")) else category(g, x if g == "validator" else None, str(x))
                tax[(cat, c["setting"], c["language"])] += 1
        tax.update({("gate_false_positive", c["setting"], c["language"]): sum(1 for a in c["adjudication"] if a["decision"] == "clear")}) if any(a["decision"] == "clear" for a in c["adjudication"]) else None
        for r in c["retries"]["items"]: retry[r["cause"]] += 1
        for role, w in c["cost"]["by_role"].items():
            if role != "model_check": comp[c["setting"]][role].append(w["usd"])
    base = [c for c in cs if c["setting"] == "baseline" and not c["verdict"]["void"]]
    def agg(setting):
        z = [c for c in cs if c["setting"] == setting and not c["verdict"]["void"]]
        return {"n": len(z), "spotless": sum(1 for c in z if c["verdict"]["status"] == "gate-clean"), "usd": sum(c["cost"]["usd"] for c in z)}
    levers = []
    b = agg("baseline"); bpa = b["usd"] / b["n"] * INR if b["n"] else None
    for s in sorted({c["setting"] for c in cs} - {"baseline"}):
        a = agg(s)
        if not a["n"] or bpa is None: continue
        pa = a["usd"] / a["n"] * INR; levers.append({"setting": s, "inr_per_attempt": round(pa, 2), "delta_vs_baseline_inr": round(pa - bpa, 2), "spotless": f"{a['spotless']}/{a['n']}", "baseline_spotless": f"{b['spotless']}/{b['n']}",
                                                      "note": "observed on n calls (each plan once); chance cannot be excluded"})
    levers = sorted([l for l in levers if l["delta_vs_baseline_inr"] < 0], key=lambda l: l["delta_vs_baseline_inr"])[:5]
    return {"taxonomy": [{"category": k[0], "setting": k[1], "language": k[2], "n": n} for k, n in sorted(tax.items())],
            "retry_cause_ranking": retry.most_common(), "cost_per_component_usd_mean_by_setting": {s: {r: round(sum(v) / len(v), 5) for r, v in d.items()} for s, d in comp.items()},
            "cheapest_levers": levers, "baseline": {"n": b["n"], "spotless": b["spotless"], "inr_per_attempt": round(bpa, 2) if bpa is not None else None},
            "inr_per_spotless_by_setting": {s: (round(agg(s)["usd"] * INR / agg(s)["spotless"], 2) if agg(s)["spotless"] else None) for s in sorted({c["setting"] for c in cs})}}


def ranking(calls: dict) -> list[dict]:
    """settings ranked on spotless AND realism (void calls excluded); n is 1-2 calls per setting."""
    from zen.evaluation.realism_verdict import rank_key
    by = collections.defaultdict(list)
    for c in calls.values():
        if isinstance(c.get("verdict"), dict) and not c["verdict"]["void"]: by[c["setting"]].append(c)
    rows = []
    for s, cs in by.items():
        sp = sum(1 for c in cs if c["verdict"]["status"] == "gate-clean"); rl = sum(1 for c in cs if c["realism_verdict"]["verdict"] == "REALISTIC")
        bl = sum(1 for c in cs if c["realism_verdict"]["verdict"] == "BORDERLINE"); both = sum(1 for c in cs if c["verdict"]["status"] == "gate-clean" and c["realism_verdict"]["verdict"] == "REALISTIC")
        usd = sum(c["cost"]["usd"] for c in cs)
        rows.append({"setting": s, "calls": len(cs), "spotless": sp, "realistic": rl, "borderline": bl, "spotless_and_realistic": both, "inr_per_attempt": round(usd * INR / len(cs), 2),
                     "inr_per_spotless_and_realistic": round(usd * INR / both, 2) if both else None, "provisional": any(c.get("provisional") for c in cs), "_k": rank_key(sp, len(cs), rl)})
    rows.sort(key=lambda r: (r["_k"], r["inr_per_attempt"]))
    for r in rows: r.pop("_k")
    return rows


def open_questions(b: dict) -> list[str]:
    cs = list(b["calls"].values()); void = [c for c in cs if isinstance(c.get("verdict"), dict) and c["verdict"]["void"]]
    q = ["Checkpoint realisation: not measurable here (the v3 screening engine has no M-META checkpoint sets).",
         "Invariant false positives (commitments, workflow steps) were not hand-classified; spotless here means no gate or audit failure as generated.",
         "n is 1 call per setting and plan: model effects cannot be separated from sampling noise; nothing here supports an adoption decision.",
         "The auditor's attribution (agent versus caller) is not parsed; audit findings are counted under 'agent' in the taxonomy.",
         "Ref2 comparisons use one call per language: values are reported against the production band but are not a distribution test.",
         "Cost is the configured price table (Vertex prices are ASSUMED; Vertex cached tokens are billed at the uncached price): ₹ figures are comparable between settings, not billing records.",
         "Whether the corrected pickup gate generalises beyond the 8 pickup lines the engine can say is untested (a structural test covers every listed line).",
         "Why the same hi-IN baseline call hit the 12-agent-turn cap while other settings finished: the agent's repeated reconfirmation is observed; whether a stricter or looser consent reading is intended is a policy question for the owner."]
    if void: q.append(f"{len(void)} voided calls (pipeline defect) await re-run after the full suite passes; their cost is reported as void spend.")
    if b.get("judges"): q.append("Judge scoring was stopped after the first adjudicator candidate; adjudicator/auditor results are partial.")
    return q


def md_call(c: dict) -> str:
    v = c.get("verdict")
    if not isinstance(v, dict): return f"# {c['job']}\n\nNo call file: {c.get('note')}\n"
    L = [f"# {c['job']}", "", f"Setting **{c['setting']}** · plan {c['plan_id']} ({c['language']}, {c['direction']}, {c['archetype']}) · verdict **{v['status']}**" + (f" · VOID: {v['void_reason']}" if v["void"] else ""), "",
         f"Config hash `{c['config']['hash']}` · commit {c['config']['commit']} (dirty files: {len(c['config'].get('dirty_files') or [])}) · seed {c['config']['seed']} · STT profile {c['config']['stt_profile']}", "",
         "## Roles (observed from the ledger)", "", "| Role | Profile | Served model | Thinking | Requests |", "|---|---|---|---|---|"]
    for r, x in c["config"]["roles"].items():
        if isinstance(x, dict) and "profile" in x: L.append(f"| {r} | {', '.join(x['profile'])} | {', '.join(x['served_model'])} | {', '.join(str(k.get('thinking_for_this_stage')) for k in x['config'])} | {x['requests']} |")
    t = c["turns"]; L += ["", f"## Shape\n\nTurns caller/agent {t['caller']}/{t['agent']} (total {t['total']}; ref2 {t['ref2_slice']}: median {t['ref2_median']}, p90 {t['ref2_p90']}). Ending: {c['ending']['closing_turn']}, last speaker {c['ending']['last_speaker']}, end_call marker {c['ending']['agent_end_call_marker']}. Plan outcome {c['plan_fidelity']['planned']} → realised {c['plan_fidelity']['realised']}. Goal status: {c['goal']['goal_status']}; tool calls: {c['goal']['tool_calls']}.",
                    "", f"First failing check: {v['first_failing_check']}", "", "Gates: " + json.dumps(v["gates"], ensure_ascii=False)[:1500]]
    L += ["", "## Cost waterfall (USD / ₹)", "", "| Role | Requests | Input | Cached | Output | Reasoning | $ | ₹ | Cache hit | Latency p50/p90 s |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r, w in c["cost"]["by_role"].items(): L.append(f"| {r} | {w.get('requests', 0)} | {w.get('input_uncached', 0)} | {w.get('cached', 0)} | {w.get('output', 0)} | {w.get('reasoning', 0)} | {w['usd']} | {w['inr']} | {w['cache_hit_rate']} | {w['latency_s']['p50']}/{w['latency_s']['p90']} |")
    L += ["", f"Total ${c['cost']['usd']} (₹{c['cost']['inr']}); retries' share {c['cost']['retries']['share']} ({c['cost']['retries']['requests']} requests)."]
    L += ["", "## Failing turns, flags and findings", ""]
    for f in c["failures"]:
        L.append(f"- **{f['kind']}** · {f['role']} · turn {f.get('turn')} · {f.get('gate')} · rule: {f.get('rule')}  \n  resolution: {f.get('resolution')}")
        if f.get("rejected_text"): L.append(f"  - rejected text: {f['rejected_text']}")
        if f.get("final_turn"):
            ft = f["final_turn"]; L.append(f"  - turn {ft['id']}: {ft['text']}" + (f"  \n  - preceding ({ft['preceding']['who']} {ft['preceding']['id']}): {ft['preceding']['text']}" if ft.get("preceding") else ""))
        if f.get("evidence"): L.append(f"  - evidence: {f['evidence'][:600]}")
    L += ["", "## Script compliance", "", json.dumps(c["script"], ensure_ascii=False)[:1800]]
    rv = c["realism_verdict"]; tb = c["turn_budget"]
    L += ["", f"## Realism verdict: {rv['verdict']}" + (" (PROVISIONAL)" if c.get("provisional") else ""), "", f"Breaches: {rv['breaches']} (core {rv['core_breaches']}; low-n call: {rv['low_n_call']})", "", "| Statistic | Value | Production | Tolerance band | Position |", "|---|---|---|---|---|"]
    L += [f"| {k} | {x.get('value')} | {x.get('production')} | {x.get('tolerance_band')} | {x['position']}{' (policy-governed)' if x.get('policy_governed') else ''} |" for k, x in rv["stats"].items()]
    L += ["", f"## Turn budget\n\nCap {tb['cap']} ({tb['cap_source']}); agent turns {tb['agent_turns_total']}; beat turns {tb['beat_turns']}; counted toward the cap {tb['counted_toward_cap']}; cap hit {tb['cap_hit']}; goal {tb['goal_done']}; **goal pending at cap: {tb['goal_pending_at_cap']}**; grace turns used {tb['grace_used']}.",
          f"Caller's last request before the close: {tb['caller_last_request_before_close']}", f"Forced closing: {tb['forced_closing']}"]
    L += ["", f"## Pickup and plan context\n\nPickup line: {c['pickup']}", f"Persona: {json.dumps(c['plan_context']['persona'], ensure_ascii=False)}", f"Planned outcome: {c['plan_context']['planned_outcome']}", f"Caller private context: {json.dumps(c['plan_context']['caller_private'], ensure_ascii=False)[:1800]}", "", "Beat queue:", ""]
    L += [f"- beat {b['k']} {b['kind']} plant={b['plant']} fired at turn {b['fired_at_turn']} done={b['done']}: {b['line']}" for b in c["plan_context"]["beat_queue"]]
    L += ["", "## Caller guard rejections", ""]
    L += [f"- turn {g['turn']} {g['type']} goal_done={g['goal_state']['goal_done']} beat={g['beat']}: **{g['classification']}**  \n  agent line before: {g.get('agent_line_before')}  \n  rejected: {g['rejected_text']}  \n  nudge: {g['nudge_text']}  \n  regenerated: {g['regenerated_text']}" for g in c["caller_guard"]] or ["none"]
    L += ["", "## Audit findings (full text, attribution parsed)", ""]
    for blk in c["audit_full"]:
        L += [f"- [{f['auditor']}{' SCREENING-ONLY' if f['screening_only'] else ''}] turn {f['turn']} item {f['item']}: {f['full_text']}  \n  attribution: **{f['attribution']['who']}** ({f['attribution']['why']}); turn text: {f['turn_text']}" for f in blk["findings"]] or ["none"]
    L += ["", "## Adjudication votes", ""] + ([f"- {a['gate']} {a['event']} ({a['version']}), voters {a['voter_served_model']}: tally {a['tally']} -> {a['decision']}  \n  " + " | ".join(f"{v['verdict']}: {v['reason']}" for v in a["votes"]) for a in c["adjudication_votes"]] or ["none"])
    L += ["", "## Tokens per role and turn", "", "| Role | Turn | Requests | Input | Cached | Output | Reasoning | $ |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| {x['role']} | {x['turn']} | {x.get('requests')} | {x.get('input_uncached', 0)} | {x.get('cached', 0)} | {x.get('output', 0)} | {x.get('reasoning', 0)} | {x.get('usd')} |" for x in c["tokens"]["per_role_turn"]]
    L += ["", c["tokens"]["note"], "", "Tightener requests (thinking configured at the call's commit):"] + [f"- {q['ref']}: level {q['thinking_level_configured']}, reasoning {q['reasoning']}, output {q['output']}, {q['latency_s']} s" for q in c["tokens"]["requests"] if q["role"] == "tightener"]
    L += ["", "## Script per turn", "", "Caller profile " + str(c["script_turns"]["caller_profile"]) + ": " + ", ".join(f"{t['n']}:{t['label']}{'!' if t['violation'] else ''}" for t in c["script_turns"]["caller_turns"]), "", "Agent rule failures: " + (", ".join(f"{t['event']}" for t in c["script_turns"]["agent_turns"] if t["verdict"] == "fail") or "none")]
    L += ["", "## Transcript with tool results inline and per-number grounding (synthetic)", ""]
    ti = {t["id"]: t for t in c["tool_inline"]}
    for x in c["transcript"]:
        if x["who"] == "agent" and x["id"] in ti:
            for p_ in ti[x["id"]]["tools_before"]: L.append(f"    - tool `{p_['call']}` {json.dumps(p_.get('arguments'), ensure_ascii=False)} -> {json.dumps(p_.get('result'), ensure_ascii=False)[:300]}")
        L.append(f"{x['n']}. **{x['who']}** `{x['id']}`: {x['text']}" + (f"  \n    heard: {x['heard']}" if x.get("heard") and x["heard"] != x["text"] else ""))
        if x["who"] == "agent" and x["id"] in ti and ti[x["id"]]["numbers"]: L.append("    - figures: " + "; ".join(f"{n['number']} <- {n['source']}" for n in ti[x["id"]]["numbers"]))
    return "\n".join(L) + "\n"


def md_main(b: dict) -> str:
    cs = [c for c in b["calls"].values()]; ag = b["aggregates"]
    banner = ["**PROVISIONAL.** Every call here ran on an uncommitted tree (commit 7f5b60a + uncommitted files) with the defects listed in the owner's review (voided opening gate, turn cap, hang-up guard, derived dates, tightener thinking). Nothing here supports an adoption decision.", ""] if b.get("provisional") else []
    L = ["# Screening diagnostic bundle", ""] + banner + [ f"Built {b['built_at']} · phase: {b['phase']} · run `{b['run']}` · {len(cs)} jobs with data · build errors: {len(b['build_errors'])} · strings withheld by the production-text guard: {b['guard_withheld_strings']}", "",
         "Only synthetic generated text appears. All numbers are computed from the stored ledgers and events. Taxonomy and suspects use builder heuristics (rules below), not validated labels.", "",
         "## 1. Runs and settings", "", "| Job | Setting | Plan | Lang | Config hash | Agent | Caller | Auditor | Commit |", "|---|---|---|---|---|---|---|---|---|"]
    for c in cs:
        r = c["config"]["roles"]; g = lambda k: ", ".join(r.get(k, {}).get("profile", [])) if isinstance(r.get(k), dict) else "-"
        L.append(f"| [{c['job']}](calls/{c['job']}.md) | {c['setting']} | {c['plan_id']} | {c['language']} | `{c['config']['hash']}` | {g('agent')} | {g('caller')} | {g('auditor')} | {str(c['config']['commit'])[:8]} +{len(c['config'].get('dirty_files') or [])} dirty |")
    L += ["", "Dropped settings (no call, no cost): " + (", ".join(f"{k}: {v.get('profiles')} (model check failed)" for k, v in b["dropped_settings"].items()) or "none"), "",
          "## 2. Per call: verdict, shape, cost", "", "| Job | Verdict | First failing check | Turns c/a (ref2 median) | Ending | Plan→realised | Retries | ₹ | Script fails agent/caller | Wall s |", "|---|---|---|---|---|---|---|---|---|---|"]
    for c in cs:
        v = c["verdict"]
        if not isinstance(v, dict): L.append(f"| {c['job']} | {c.get('verdict')} | - | - | - | - | - | {c['cost']['inr']} | - | - |"); continue
        t = c["turns"]; L.append(f"| [{c['job']}](calls/{c['job']}.md) | {'**VOID**' if v['void'] else v['status']} | {first_failure(c)} | {t['caller']}/{t['agent']} ({t['ref2_median']}) | {c['ending']['closing_turn'] and c['ending']['closing_turn'].get('after')} | {c['plan_fidelity']['planned']}→{c['plan_fidelity']['realised']} | {c['retries']['count']} | {c['cost']['inr']} | {len(c['script']['agent_rule_failures'])}/{len(c['script']['caller_violations'])} | {c['time']['call_wall_s']} |")
    L += ["", "## 3. Same-plan comparisons (model effects separable from plan effects)", ""]
    for pid, p in b["same_plan"].items():
        L += [f"### {pid} ({p['language']}, {p['settings']} settings with a call)", ""]
        if p["pipeline_suspects"]: L += [f"**PIPELINE SUSPECT** (present in every setting): {', '.join(p['pipeline_suspects'])}", ""]
        if p["model_suspects"]: L += ["**MODEL SUSPECTS** (one setting only): " + "; ".join(f"{m['failure']} only in {m['only_in']}" for m in p["model_suspects"]), ""]
        L += ["| Setting | Turns c/a | First failure | Verdict | $ | First divergence from baseline |", "|---|---|---|---|---|---|"]
        for r in p["rows"]: L.append(f"| {r['setting']}{' (void)' if r['void'] else ''} | {r['caller_turns']}/{r['agent_turns']} | {r['first_failure']} | {r['verdict']} | {r['usd']} | {r['first_divergence_from_baseline'] or '-'} |")
        L.append("")
    L += ["## 3b. Settings ranked on spotless AND realism", "", "Pre-registered realism verdict (realism-verdict/1): breaches of the production bands, script failures counted. Void calls excluded. n is 1-2 per setting: this is a screen, not evidence.", "",
          "| Rank | Setting | Calls | Spotless | Realistic | Borderline | Both | ₹/attempt | ₹/spotless+realistic | Provisional |", "|---|---|---|---|---|---|---|---|---|---|"]
    L += [f"| {i + 1} | {r['setting']} | {r['calls']} | {r['spotless']} | {r['realistic']} | {r['borderline']} | {r['spotless_and_realistic']} | {r['inr_per_attempt']} | {r['inr_per_spotless_and_realistic']} | {r['provisional']} |" for i, r in enumerate(b["ranking"])]
    L += ["", "Per-call realism verdicts: " + ", ".join(f"{c['setting']}/{c['plan_id']}: {c['realism_verdict']['verdict']}" for c in cs if isinstance(c.get("verdict"), dict) and not c["verdict"]["void"]), "",
          "## 3c. Turn budget (calls that hit the cap with the goal action pending are FLAGGED)", "", "| Job | Cap (source) | Agent turns | Beat turns | Counted toward cap | Cap hit | Goal pending at cap | Forced closing |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| [{c['job']}](calls/{c['job']}.md) | {c['turn_budget']['cap']} ({c['turn_budget']['cap_source']}) | {c['turn_budget']['agent_turns_total']} | {c['turn_budget']['free_turns']} | {c['turn_budget']['counted_toward_cap']} | {c['turn_budget']['cap_hit']} | {'**FLAG: YES**' if c['turn_budget']['FLAG_cap_hit_with_goal_pending'] else 'no'} | {(c['turn_budget']['forced_closing']['text'] or '-')[:90]} |" for c in cs if isinstance(c.get("verdict"), dict) and not c["verdict"]["void"]]
    L += ["", "## 3d. Caller guard rejections (every one)", "", "| Job | Turn | Type | Goal done | Classification | Rejected text | Nudge | Regenerated |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| {c['job']} | {g['turn']} | {g['type']} | {g['goal_state']['goal_done']} | {g['classification']} | {g['rejected_text'][:70]} | {g['nudge_text'][:60]} | {g['regenerated_text'][:70]} |" for c in cs if isinstance(c.get("verdict"), dict) for g in c["caller_guard"]]
    L += ["", "## 4. Aggregates", "", "### Failure taxonomy (category × setting × language)", "", "| Category | Setting | Lang | n |", "|---|---|---|---|"] + [f"| {t['category']} | {t['setting']} | {t['language']} | {t['n']} |" for t in ag["taxonomy"]]
    L += ["", "Classification rules (builder's heuristics):", ""] + [f"- **{k}**: {v}" for k, v in b["classification_rules"].items()]
    L += ["", "### Retry causes", ""] + [f"- {k}: {n}" for k, n in ag["retry_cause_ranking"]]
    L += ["", f"### ₹/attempt and ₹/spotless (void calls excluded)", "", f"Baseline: {ag['baseline']}", "", "| Setting | ₹/spotless |", "|---|---|"] + [f"| {s} | {v} |" for s, v in ag["inr_per_spotless_by_setting"].items()]
    L += ["", "### Cost per component (mean $ per call, by setting)", "", "| Setting | " + " | ".join(sorted({r for d in ag["cost_per_component_usd_mean_by_setting"].values() for r in d})) + " |", "|---|" + "---|" * len({r for d in ag["cost_per_component_usd_mean_by_setting"].values() for r in d})]
    roles = sorted({r for d in ag["cost_per_component_usd_mean_by_setting"].values() for r in d})
    L += [f"| {s} | " + " | ".join(str(d.get(r, "-")) for r in roles) + " |" for s, d in ag["cost_per_component_usd_mean_by_setting"].items()]
    L += ["", "### The 5 cheapest levers with the quality observed", ""] + [f"- {l['setting']}: ₹{l['inr_per_attempt']}/attempt ({l['delta_vs_baseline_inr']:+}), spotless {l['spotless']} vs baseline {l['baseline_spotless']}. {l['note']}" for l in ag["cheapest_levers"]]
    L += ["", "## 5. Failing turns", "", "Every rejected draft, adjudication flag and audit finding, with the generated text, is in `calls/<job>.md` and `diag.json` (key `failures`). Counts by type:", ""]
    cnt = collections.Counter((f["kind"], f.get("gate")) for c in b["calls"].values() for f in c.get("failures", []))
    L += ["| Kind | Gate / type | n |", "|---|---|---|"] + [f"| {k} | {g} | {n} |" for (k, g), n in cnt.most_common()]
    L += ["", "## 6. Open questions", ""] + [f"- {q}" for q in b["open_questions"]]
    if b["build_errors"]: L += ["", "## Build errors", ""] + [f"- {e}" for e in b["build_errors"]]
    return "\n".join(L) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--run", default=str(Path.home() / "zen_experiments/screen-s1")); ap.add_argument("--out", default=str(Path.home() / "zen_experiments/screening/diag"))
    ap.add_argument("--phase", default="unspecified"); a = ap.parse_args()
    run, out = Path(a.run).expanduser(), Path(a.out).expanduser(); (out / "calls").mkdir(parents=True, exist_ok=True)
    out.parent.chmod(0o700); out.chmod(0o700); (out / "calls").chmod(0o700)
    b = build(run, out, a.phase)
    (out / "diag.json").write_text(json.dumps(b, ensure_ascii=False, indent=1, default=str)); (out / "DIAG.md").write_text(md_main(b))
    for name, c in b["calls"].items():
        (out / "calls" / f"{name}.json").write_text(json.dumps(c, ensure_ascii=False, indent=1, default=str)); (out / "calls" / f"{name}.md").write_text(md_call(c))
    with open(out / "HISTORY.md", "a") as f: f.write(f"- {b['built_at']} · {a.phase} · {len(b['calls'])} jobs · build errors {len(b['build_errors'])} · withheld strings {b['guard_withheld_strings']}\n")
    for f in list(out.rglob("*.md")) + list(out.rglob("*.json")): f.chmod(0o600)                  # private: synthetic text, but still mode 600
    print(json.dumps({"out": str(out), "jobs": len(b["calls"]), "errors": b["build_errors"][:5], "withheld": b["guard_withheld_strings"]}))


if __name__ == "__main__":
    main()
