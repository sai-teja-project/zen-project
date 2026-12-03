"""Paid pooled equivalence test Control vs (b2): pre-registration, live status, early stop and the final verdict (amendment 27). Offline, no model calls, no text printed.

  equiv_evaluate.py prereg  --out <run_dir>              write PREREGISTRATION.json (criteria fixed BEFORE the run; its sha256 is recorded)
  equiv_evaluate.py status  --out <run_dir> [--loop 20]  write EQUIV_STATUS.json (per-arm cumulative metrics vs QUALITY_FLOOR/1, early-stop status, spend)
  equiv_evaluate.py verdict --out <run_dir>              write EQUIV_VERDICT.json (ADOPT / REJECT / INCOMPLETE) and EQUIV_VERDICT.md

Arms: setting `equiv-control` (profile zen-v3-gold) and `equiv-b2` (profile zen-v3-gold-b2), same plans and seed, paired by plan id.
Definitions (fixed in the pre-registration):
  spotless      = a completed, non-void call with no failed gate (the harness's gates dict is empty: this includes the blocking audit; adjudicated-cleared flags are not gates).
  hard-gate hit in an accepted call = an accepted (spotless) call whose stored validation has errors, or whose stored end-of-call deterministic gate list is non-empty
                  (belt and braces: independent of the harness's `gates` key). Rejected calls are reported by gate, not counted here.
  application-verified plants = scripts/rescore_plant_realisation.py (an stt_confusion counts only if the channel applied the corruption).
  required confirmations = consent-kind agent turns followed within the next agent turn by a policy-guarded mutating tool call (scripts/diagnose_agent_overasking.py);
                  `guarded_without_confirmation` = mutating tool calls NOT preceded by a consent-kind agent turn.
  realism (hi-IN, REF-2 hi/automotive, 95% CI bands; Tamil is report-only): ref2 rows from scripts/ref2_gold_t2.py on the pooled arm calls.
"""
import argparse, hashlib, json, math, os, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
INR = 96.0
ARMS = {"control": "equiv-control", "b2": "equiv-b2"}
CORE = ("question_ending_rate", "consent_back_to_back_rate", "agent_words.all.p90", "caller_words.statement.p90")
HI_MOVE = ("q_kind_rate.consent", "consent_back_to_back_rate", "unprompted_offer_rate")
MUTATING = r"^(cancel|reschedule|book|schedule|create|update|approve|escalate|close|register|raise|apply)"
EARLY_AFTER = 10


def criteria() -> dict:
    """the pre-registered criteria (owner 2026-12-02/03). Thresholds derive from registries/evaluation/quality_floor.yaml (QUALITY_FLOOR/1, approved)."""
    import yaml
    f = yaml.safe_load((REPO / "registries/evaluation/quality_floor.yaml").read_text())["floor"]
    sp, pl, au = f["spotless_rate"]["value"], f["planted_realisation"]["value"], f["audit_findings_per_call"]["value"]
    return {
        "version": "equiv-b2-prereg/1", "floor_source": "registries/evaluation/quality_floor.yaml (QUALITY_FLOOR/1 approved 2026-12-02)",
        "design": {"arms": ["equiv-control (zen-v3-gold)", "equiv-b2 (zen-v3-gold-b2)"], "plans_per_arm": 40, "languages": "hi-IN 20 + ta-IN 20", "seed": 2701, "paired": "by plan id",
                   "cap_usd": 24.0, "hard_stop": True, "same_roles": {"caller": "engine-claude-opus", "agent": "vertex-gemini-4-neon", "audit": "engine-claude-opus"},
                   "caller_length_bands": "ON in both arms (existing move-agnostic bands, ZEN_CALLER_REALISM=1). Move-conditioned caller bands are OFF in both arms (not implemented); that fix is a separate, later test (owner 2026-12-03)"},
        "quality_floor": {
            "spotless_lower_bound": {"rule": "one-sided 90% Wilson lower bound of the (b2) spotless rate >= floor - 0.10", "floor": sp, "threshold": round(sp - 0.10, 3)},
            "hard_gate_hits_in_accepted_calls": {"rule": "== 0 (b2)"},
            "application_verified_plants": {"rule": "(b2) rate >= floor - 0.10", "floor": pl, "threshold": round(pl - 0.10, 3)},
            "core_realism_not_worse": {"rule": "hi-IN pooled REF-2 rows for the core stats " + ", ".join(CORE) + ": (b2) inside-band count >= floor inside-count and >= Control; "
                                       "a stat inside its band at the floor must stay inside; question_ending_rate must stay inside [0.534, 0.623]", "floor_inside_core": 1},
            "audit_findings_per_call": {"rule": "(b2) <= floor + 0.10", "floor": au, "threshold": round(au + 0.10, 3)}},
        "required_confirmations": {"rule": "(b2) total consent turns before guarded actions >= Control total on completed pairs, and guarded_without_confirmation(b2) <= Control"},
        "realism_must_rise": {"rule": "hi-IN: for each of consent-kind rate, back-to-back consent, unprompted offers, (b2) is closer to its REF-2 band than Control and than the floor value (T5), "
                              "and the question-ending rate stays inside its band", "stats": list(HI_MOVE)},
        "early_stop": {"after_plans_per_arm": EARLY_AFTER, "stop_if": ["(b2) has any hard-gate hit in an accepted call", "(b2) spotless count <= Control spotless count - 3"]},
        "verdict_rule": "ADOPT only if every quality-floor criterion, required confirmations and realism-must-rise all pass on >= 40 complete pairs; REJECT if any fails or the early stop fires; "
                        "INCOMPLETE if the run ended (cap or failure) before 40 pairs with no failed criterion. Nothing is adopted without the owner's go.",
        "definitions": __doc__}


def addendum1(pre_sha: str) -> dict:
    """pre-launch definition fix (owner review of equiv-smoke, 2026-12-03). Written BEFORE any paid call; the original PREREGISTRATION.json is untouched."""
    return {"version": "equiv-b2-prereg-addendum/1", "date": "2026-12-03", "amends": {"file": "PREREGISTRATION.json", "sha256": pre_sha}, "written_before_first_paid_call": True,
            "reason": "equiv-smoke review: the agent's imperative request 'Please confirm if you would like me to cancel it' (no question mark) was not counted as a confirmation, so required_confirmations read 0 and guarded_without_confirmation 1. "
                      "The pre-registered kind-based reading only sees turns that end with '?'.",
            "fix": {"required_confirmations": "counted with confirmation-detector/2 (src/zen/evaluation/confirmation.py): the agent turn before a guarded mutating tool call asks the caller to confirm, agree or permit, in English, Hindi (Devanagari and Roman) or Tamil (Tamil script and Roman), with or without '?', or is a read-back tag question",
                    "guarded_without_confirmation": "mutating tool calls whose preceding agent turn is not such a request",
                    "criterion_unchanged": "(b2) required confirmations >= Control, and guarded_without_confirmation (b2) <= Control; thresholds are not changed",
                    "legacy_numbers": "the old kind-based count (consent kind before a guarded action) is still reported as legacy_kind_*; REF-2 metrics (question-mix/2) are unchanged"},
            "added_report_only_metrics": ["language rule: full-English turns (>= 4 words, heuristic) per call and arm; engine realism-verdict script breaches (agent_script_rule, caller_stt_profile)",
                                          "production overlap: privacy_note events, distinct production phrases and guard refusals per call and arm (listed under Failures by cause)"],
            "kats": ["tests/unit/test_confirmation_detector.py"], "move_conditioned_caller_bands": "OFF in both arms (unchanged)"}


def wilson_lb(k: int, n: int, z: float = 1.2816) -> float | None:
    if not n: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return round((c - r) / d, 4)


def jobs_of(out: Path) -> list[dict]:
    f = out / "pool_state.json"
    return json.loads(f.read_text()).get("jobs", []) if f.exists() else []


def load_call(out: Path, j: dict) -> dict | None:
    fs = sorted((out / "jobs" / (j.get("dir") or "")).glob("calls/*.json")) if j.get("dir") else []
    return json.loads(fs[0].read_text()) if fs else None


def cost_of(out: Path, j: dict) -> dict:
    by = {}; f = out / "jobs" / (j.get("dir") or "x") / "api_ledger.jsonl"
    for l in (f.read_text().splitlines() if f.exists() else []):
        try: r = json.loads(l)
        except Exception: continue
        k = r.get("stage") or r.get("role") or "other"; by[k] = by.get(k, 0.0) + (r.get("cost_usd") or 0.0)
    return by


HARD_GATE_VERSION = os.environ.get("ZEN_HARD_GATE_DEF", "hard-gate-hit/1")      # existing pre-registrations (equiv-b2) stay on /1; new ones set /2
HARD_GATE_DEF = "hard-gate-hit/2"      # amendment 28 (owner 2026-12-03): flags the adjudicator cleared are not hits. Applies to tests pre-registered after 2026-12-03; NOT retroactive (equiv-b2 stage 1 used /1).


def hard_hits(c: dict, version: str = HARD_GATE_DEF) -> int:
    """number of hard-gate hits in an accepted call. /1: every validation error or end-of-call gate; /2: those the end-of-call adjudicator did not clear (3 votes)."""
    side = c.get("side") or {}; errs = list((c.get("validation") or {}).get("errors") or []) + list(side.get("gate_failures_by_gate_end") or [])
    if version.endswith("/1"): return 1 if errs else 0
    cleared = {str(a.get("gate") or "").split(" ")[0] for a in side.get("adjudications") or [] if a.get("stage") == "end-of-call" and a.get("decision") == "clear"}
    return sum(1 for e in errs if str(e).split(" ")[0] not in cleared)


def arm_metrics(out: Path, arm: str, calls: list[tuple[dict, dict]], scratch: Path) -> dict:
    """calls = [(job, call_json)] of completed non-void calls of one arm."""
    import re
    n = len(calls); gates_by = {}; spotless = 0; hard = 0; audit_calls = 0; cost = {}; langs = {"hi": 0, "ta": 0}
    sp_ids = []
    for j, c in calls:
        g = c.get("gates") or {}; langs[(c["plan"]["language"] or "hi")[:2]] += 1
        for k in g: gates_by[k] = gates_by.get(k, 0) + 1
        ok = not g
        if ok:
            spotless += 1; sp_ids.append(c["plan"]["plan_id"])
            hard += 1 if hard_hits(c, HARD_GATE_VERSION) else 0
        if "audit" in g: audit_calls += 1
        for k, v in cost_of(out, j).items(): cost[k] = cost.get(k, 0.0) + v
    total = sum(cost.values())
    d = scratch / arm; (d / "calls").mkdir(parents=True, exist_ok=True)
    for f in (d / "calls").glob("*.json"): f.unlink()
    for j, c in calls: (d / "calls" / f"{c['plan']['plan_id']}.json").write_text(json.dumps(c))
    from rescore_plant_realisation import rescore
    pl = rescore(d)["totals"]
    import diagnose_agent_overasking as DO
    oa = DO.analyse(d)
    guard = {"guarded_actions": 0, "guarded_without_confirmation": 0, "required_confirmations": 0, "legacy_kind_consent_before_guarded": 0}
    lang_rule = {"calls_with_full_english_turn": 0, "full_english_agent_turns": 0, "full_english_caller_turns": 0, "calls_flagged_by_engine_verdict": 0}
    priv = {"notes": 0, "distinct_phrases": 0, "guard_refusals": 0, "calls_with_overlap": 0}; per_call = {}
    from zen.evaluation.question_mix import kind
    from zen.evaluation import confirmation as CF
    for j, c in calls:
        ev = c["trace"].get("events") or []; last_text = ""; last_kind = None; lang = c["plan"]["language"]; fe_a = fe_c = 0
        for e in ev:
            if e["type"] == "agent_generated":
                last_text = (e.get("raw_text") or e.get("text") or "").replace("<end_call/>", ""); last_kind = kind(last_text) or "statement"
                fe_a += bool(CF.language_of_turn(last_text, lang)["full_english"])
            elif e["type"] == "stt_final": fe_c += bool(CF.language_of_turn(e.get("text") or "", lang)["full_english"])
            elif e["type"] == "tool_call" and re.match(MUTATING, e.get("tool_name") or "", re.I):
                guard["guarded_actions"] += 1; ok = CF.asks_confirmation(last_text, lang)["is_confirmation"]
                guard["required_confirmations"] += ok; guard["guarded_without_confirmation"] += (not ok); guard["legacy_kind_consent_before_guarded"] += last_kind == "consent"
        lang_rule["full_english_agent_turns"] += fe_a; lang_rule["full_english_caller_turns"] += fe_c; lang_rule["calls_with_full_english_turn"] += bool(fe_a or fe_c)
        f = out / "jobs" / (j.get("dir") or "x") / "live/events.jsonl"; notes = 0; sigs = set(); ref = 0
        for l in (f.read_text(errors="ignore").splitlines() if f.exists() else []):
            if '"privacy_note"' in l or '"privacy_guard"' in l:
                try: e = json.loads(l)
                except Exception: continue
                if e.get("type") == "privacy_note":
                    notes += 1; sigs |= {(h.get("words"), h.get("production_records"), h.get("chars")) for h in (e.get("payload") or {}).get("hits") or []}
                elif e.get("type") == "privacy_guard": ref += 1
        priv["notes"] += notes; priv["distinct_phrases"] += len(sigs); priv["guard_refusals"] += ref; priv["calls_with_overlap"] += bool(sigs or ref)
        per_call[c["plan"]["plan_id"]] = {"full_english_agent_turns": fe_a, "full_english_caller_turns": fe_c, "privacy_notes": notes, "distinct_production_phrases": len(sigs), "privacy_guard_refusals": ref}
    ref2 = {}
    try:
        import ref2_gold_t2 as R2
        R2.main(d, scratch / f"{arm}_ref2.json"); ref2 = json.loads((scratch / f"{arm}_ref2.json").read_text())
    except Exception as e:  # noqa: BLE001
        ref2 = {"error": f"{type(e).__name__}: {str(e)[:120]}"}
    hi = (ref2.get("hi") or {}).get("rows") or {}
    rows = {k: {"value": v.get("gold_t2"), "production": v.get("production"), "band": v.get("band"), "verdict": v.get("verdict"), "pass_fail": v.get("use_in_pass_fail")} for k, v in hi.items()}
    inside = lambda ks: sum(1 for k in ks if (rows.get(k) or {}).get("verdict") == "inside")      # noqa: E731
    return {"calls": n, "by_language": langs, "spotless": spotless, "spotless_rate": round(spotless / n, 4) if n else None, "spotless_wilson_lb90": wilson_lb(spotless, n),
            "rejected_by_gate": gates_by, "hard_gate_hits_in_accepted": hard, "audit_call_rate": round(audit_calls / n, 4) if n else None,
            "plants": pl, "overasking": {k: oa.get(k, 0) for k in ("agent_turns", "question_ending", "kind.consent", "consent.required_before_guarded_action", "consent.send_offer_then_sent",
                                                                  "consent.unprompted_offer_no_action", "consent.other_no_action", "consent_b2b_repeated_ask", "consent_b2b_with_tool_between",
                                                                  "unprompted_offers_total", "kind.check_in", "kind.missing_value")},
            "guard": guard, "language_rule": lang_rule, "production_overlap": priv, "per_call_flags": per_call, "cost_usd_by_role": {k: round(v, 4) for k, v in sorted(cost.items(), key=lambda x: -x[1])}, "cost_usd": round(total, 4),
            "inr_per_spotless": round(total * INR / spotless, 1) if spotless else None, "inr_per_attempt": round(total * INR / n, 1) if n else None,
            "realism_hi": {"rows": {k: rows[k] for k in sorted(rows) if k in CORE + HI_MOVE + ("agent_words.all.median", "caller_words.statement.median", "q_kind_rate.check_in", "q_kind_rate.missing_value")},
                           "core_inside": inside(CORE), "pass_fail_inside": sum(1 for k, v in rows.items() if v["pass_fail"] and v["verdict"] == "inside"), "pass_fail_total": sum(1 for v in rows.values() if v["pass_fail"])},
            "spotless_plans": sp_ids}


def dist_to_band(v, band):
    if v is None or not band: return None
    return 0.0 if band[0] <= v <= band[1] else round(min(abs(v - band[0]), abs(v - band[1])), 4)


def evaluate(out: Path) -> dict:
    pre = json.loads((out / "PREREGISTRATION.json").read_text()) if (out / "PREREGISTRATION.json").exists() else criteria()
    jobs = jobs_of(out); scratch = out / "_eval"; scratch.mkdir(exist_ok=True)
    by_arm = {a: {} for a in ARMS}; counts = {a: {} for a in ARMS}; inflight = []
    for j in jobs:
        arm = next((a for a, s in ARMS.items() if j["setting"] == s), None)
        if not arm: continue
        counts[arm][j["status"]] = counts[arm].get(j["status"], 0) + 1
        if j["status"] == "running": inflight.append(j["id"])
        if j["status"] == "completed":
            c = load_call(out, j)
            if c: by_arm[arm][c["plan"]["plan_id"]] = (j, c)
    pairs = sorted(set(by_arm["control"]) & set(by_arm["b2"]))
    first10 = pairs[:EARLY_AFTER]
    metrics = {}
    for arm in ARMS:
        metrics[arm] = arm_metrics(out, arm, [by_arm[arm][p] for p in pairs], scratch)        # paired plans only
    m_c, m_b = metrics["control"], metrics["b2"]
    # early stop on the first 10 complete pairs
    es = {"after_plans_per_arm": EARLY_AFTER, "pairs_complete": len(pairs), "evaluated": len(first10) >= EARLY_AFTER, "triggered": False, "reasons": []}
    if len(first10) >= EARLY_AFTER:
        e = {a: arm_metrics(out, a + "_early", [by_arm[a][p] for p in first10], scratch) for a in ARMS}
        if e["b2"]["hard_gate_hits_in_accepted"] > 0: es["reasons"].append(f"(b2) hard-gate hit(s) in accepted calls: {e['b2']['hard_gate_hits_in_accepted']}")
        if e["b2"]["spotless"] <= e["control"]["spotless"] - 3: es["reasons"].append(f"(b2) spotless {e['b2']['spotless']} <= Control {e['control']['spotless']} - 3")
        es["triggered"] = bool(es["reasons"]); es["first10"] = {a: {"spotless": e[a]["spotless"], "hard_gate_hits_in_accepted": e[a]["hard_gate_hits_in_accepted"]} for a in ARMS}
    q = pre["quality_floor"]; res = {}
    res["spotless_lower_bound"] = {"value": m_b["spotless_wilson_lb90"], "threshold": q["spotless_lower_bound"]["threshold"], "pass": (m_b["spotless_wilson_lb90"] or 0) >= q["spotless_lower_bound"]["threshold"]}
    res["hard_gate_hits_in_accepted_calls"] = {"value": m_b["hard_gate_hits_in_accepted"], "threshold": 0, "pass": m_b["hard_gate_hits_in_accepted"] == 0}
    pv = m_b["plants"].get("rate_application_verified")
    res["application_verified_plants"] = {"value": pv, "control": m_c["plants"].get("rate_application_verified"), "threshold": q["application_verified_plants"]["threshold"], "pass": (pv or 0) >= q["application_verified_plants"]["threshold"]}
    rb, rc = m_b["realism_hi"], m_c["realism_hi"]
    qe = (rb["rows"].get("question_ending_rate") or {})
    core_ok = rb["core_inside"] >= q["core_realism_not_worse"]["floor_inside_core"] and rb["core_inside"] >= rc["core_inside"] and qe.get("verdict") == "inside"
    res["core_realism_not_worse"] = {"b2_core_inside": rb["core_inside"], "control_core_inside": rc["core_inside"], "floor_core_inside": q["core_realism_not_worse"]["floor_inside_core"], "question_ending_inside": qe.get("verdict") == "inside", "pass": bool(core_ok)}
    ap = m_b["audit_call_rate"]; res["audit_findings_per_call"] = {"value": ap, "control": m_c["audit_call_rate"], "threshold": q["audit_findings_per_call"]["threshold"], "pass": ap is not None and ap <= q["audit_findings_per_call"]["threshold"]}
    req_b, req_c = m_b["guard"]["required_confirmations"], m_c["guard"]["required_confirmations"]        # confirmation-detector/2 (addendum 1)
    res["required_confirmations"] = {"detector": "confirmation-detector/2", "b2": req_b, "control": req_c, "legacy_kind_b2": m_b["guard"]["legacy_kind_consent_before_guarded"], "legacy_kind_control": m_c["guard"]["legacy_kind_consent_before_guarded"], "guarded_without_confirmation_b2": m_b["guard"]["guarded_without_confirmation"], "guarded_without_confirmation_control": m_c["guard"]["guarded_without_confirmation"],
                                     "pass": req_b >= req_c and m_b["guard"]["guarded_without_confirmation"] <= m_c["guard"]["guarded_without_confirmation"]}
    floor_t5 = {"q_kind_rate.consent": 0.227, "consent_back_to_back_rate": 0.076, "unprompted_offer_rate": 0.061}
    rise = {}; ok = True
    for k in HI_MOVE:
        rowb, rowc = rb["rows"].get(k) or {}, rc["rows"].get(k) or {}
        db, dc, df = dist_to_band(rowb.get("value"), rowb.get("band")), dist_to_band(rowc.get("value"), rowc.get("band")), dist_to_band(floor_t5[k], rowb.get("band"))
        good = db is not None and dc is not None and db < dc and db < (df if df is not None else 9)
        rise[k] = {"b2": rowb.get("value"), "control": rowc.get("value"), "floor_T5": floor_t5[k], "band": rowb.get("band"), "dist_b2": db, "dist_control": dc, "dist_floor": df, "closer": bool(good)}; ok &= bool(good)
    rise["question_ending_inside_band"] = qe.get("verdict") == "inside"; ok &= rise["question_ending_inside_band"]
    res["realism_must_rise"] = {**rise, "pass": bool(ok)}
    fails = [k for k, v in res.items() if not v["pass"]]
    complete = len(pairs) >= pre["design"]["plans_per_arm"]
    verdict = "REJECT" if (es["triggered"] or (fails and complete)) else "ADOPT-ELIGIBLE (owner go required)" if (complete and not fails) else "RUNNING / INCOMPLETE"
    spent = sum(sum(cost_of(out, j).values()) for j in jobs)
    return {"version": "equiv-status/1", "updated": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "prereg_sha256": hashlib.sha256((out / "PREREGISTRATION.json").read_bytes()).hexdigest() if (out / "PREREGISTRATION.json").exists() else None,
            "prereg_addendum_1_sha256": hashlib.sha256((out / "PREREGISTRATION_ADDENDUM_1.json").read_bytes()).hexdigest() if (out / "PREREGISTRATION_ADDENDUM_1.json").exists() else None,
            "pairs_complete": len(pairs), "plans_per_arm": pre["design"]["plans_per_arm"], "job_counts": counts, "in_flight": inflight, "spent_usd": round(spent, 4), "cap_usd": pre["design"]["cap_usd"],
            "arms": metrics, "early_stop": es, "criteria": res, "criteria_failed_so_far": fails, "verdict": verdict}


def refresh_diag(out: Path) -> None:
    """keep the diagnostic bundle (realism verdicts, audit, adjudication per call) fresh for the monitor; offline, no spend."""
    import subprocess
    try: subprocess.run([sys.executable, str(REPO / "scripts/screen_diag.py"), "--run", str(out), "--out", str(out / "_diag"), "--phase", "equiv-b2"], cwd=REPO, timeout=120, capture_output=True,
                        env={**os.environ, "PYTHONPATH": str(REPO / "src")})
    except Exception:  # noqa: BLE001
        pass


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["prereg", "addendum1", "status", "verdict"]); ap.add_argument("--out", required=True); ap.add_argument("--loop", type=int, default=0); a = ap.parse_args()
    out = Path(a.out).expanduser(); out.mkdir(parents=True, exist_ok=True)
    if a.cmd == "prereg":
        f = out / "PREREGISTRATION.json"
        if f.exists(): sys.exit("PREREGISTRATION.json already exists; it is never overwritten")
        f.write_text(json.dumps(criteria(), indent=1, ensure_ascii=False)); print(hashlib.sha256(f.read_bytes()).hexdigest()); return
    if a.cmd == "addendum1":
        f = out / "PREREGISTRATION_ADDENDUM_1.json"
        if f.exists(): sys.exit("addendum 1 already exists; never overwritten")
        pre = out / "PREREGISTRATION.json"
        f.write_text(json.dumps(addendum1(hashlib.sha256(pre.read_bytes()).hexdigest()), indent=1, ensure_ascii=False)); print(hashlib.sha256(f.read_bytes()).hexdigest()); return
    while True:
        st = evaluate(out); (out / "EQUIV_STATUS.json").write_text(json.dumps(st, indent=1, ensure_ascii=False))
        if a.cmd == "status": refresh_diag(out)
        if a.cmd == "verdict":
            v = {**st, "version": "equiv-verdict/1"}
            v["verdict"] = ("REJECT" if (st["early_stop"]["triggered"] or (st["criteria_failed_so_far"] and st["pairs_complete"] >= st["plans_per_arm"])) else
                            "ADOPT-ELIGIBLE (owner go required)" if (st["pairs_complete"] >= st["plans_per_arm"] and not st["criteria_failed_so_far"]) else "INCOMPLETE")
            (out / "EQUIV_VERDICT.json").write_text(json.dumps(v, indent=1, ensure_ascii=False)); print(v["verdict"]); return
        if not a.loop: print(st["verdict"]); return
        time.sleep(a.loop)


if __name__ == "__main__":
    main()
