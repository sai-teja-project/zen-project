"""correctness-1 evaluation (owner milestone 2026-12-03): pre-registered pass criteria, live status, early stop, failure labels. Offline, no model call, no conversation text printed.
  c1_evaluate.py prereg  --out <run_dir>   copy registries/evaluation/correctness_1.yaml into the run folder with its sha256 (BEFORE the run)
  c1_evaluate.py status  --out <run_dir> [--loop 20]   write C1_STATUS.json (criteria so far, early stop, labels, spend)
  c1_evaluate.py verdict --out <run_dir>   write C1_VERDICT.json and .md
Arms: setting `c1` (profile zen-v3-gold-c1, all 30 plans) and `c1-control` (zen-v3-gold, 15 of the plans). Criteria apply to the c1 arm; the control arm is the comparison.
Failure labels (non-spotless calls): agent | caller | gate_false_positive | world | pipeline, from the failing gate / status by CODE rule (LABEL_OF), with call, turn and event ids; a gate not in the map is `unlabelled`
and fails the labelling criterion until classified."""
import argparse, hashlib, json, os, re, sys, time
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
ARM = "c1"; CTRL = "c1-control"
LABEL_OF = {
    "agent": {"promise", "authority", "unreturned_outcome", "result_fidelity", "eta", "arg_agreement", "claimed_success", "completeness", "ending", "repeated_line", "realism_rate", "early_close", "closing_question",
              "ungrounded_weekday", "tool_arg_unsupported", "agreed_arg", "unreturned", "fidelity", "idempotency", "order", "field", "outcome", "action_promise", "duplicate", "preconditions", "audit"},
    "caller": {"caller_drift", "hangup_pending_beat", "language", "language_en", "markup", "address", "repeat_answered", "caller_guard", "caller_repeat"},
    "world": {"caller_view_sync", "figure_check", "world_check", "grounding"},
    "pipeline": {"replay", "tool_schema", "void", "error", "provider", "opening", "budget"},
}
GATE_LABEL = {g: lab for lab, gs in LABEL_OF.items() for g in gs}


def wilson_lb(k, n, z=1.2816):
    import math
    if not n: return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return round((c - r) / d, 4)


def jobs_of(out): f = out / "pool_state.json"; return json.loads(f.read_text()).get("jobs", []) if f.exists() else []


def label_call(c: dict, j: dict) -> dict:
    """{label, gates, ids}: ids = call id, the failing turn / event ids the gate messages name (E-numbers and a-turn ids), counts only."""
    g = c.get("gates") or {}; side = c.get("side") or {}; keys = sorted(g)
    labs = {GATE_LABEL.get(k_, "unlabelled") for k_ in keys if k_ != "audit"}
    if "audit" in keys:                      # filter-1 (owner 2026-12-04): the auditor's own attribution (speaker of the turn it names), not always "agent"
        from zen.engine.correctness1 import audit_speaker
        fts = side.get("final_turns") or []; att = {audit_speaker(k_, fts) for r_ in (side.get("audit_runs") or [])[:1] for k_ in (r_.get("failures") or {})}
        labs |= {("caller" if a_ == "caller" else "agent") for a_ in att} or {"agent"}
    mm = (side.get("caller_view_sync") or {}).get("mismatches") or []
    if mm: labs.add("world")
    ids = sorted({m.group(0) for v in g.values() for x in (v if isinstance(v, list) else [v]) for m in re.finditer(r"\bE\d+\b|\bP\d{4}-\d{3}-[ac]\d+(?:-R\d)?", str(x))})[:12]
    order = ["world", "pipeline", "caller", "agent", "unlabelled"]          # when several apply the root-most label wins (a world defect is upstream of everything)
    label = next((o for o in order if o in labs), "unlabelled")
    return {"call": c["plan"]["plan_id"], "setting": j["setting"], "label": label, "gates": keys, "ids": ids, "needs_review": len(labs) > 1 or label == "unlabelled"}


def arm_calls(out: Path, setting: str):
    res = {}
    for j in jobs_of(out):
        if j["setting"] != setting or j["status"] != "completed": continue
        fs = sorted((out / "jobs" / (j.get("dir") or "x")).glob("calls/*.json"))
        if fs: c = json.loads(fs[0].read_text()); res[c["plan"]["plan_id"]] = (j, c)
    return res


def evaluate(out: Path) -> dict:
    import equiv_evaluate as E
    from zen.engine import figure_check as FC
    pre = json.loads((out / "C1_PREREGISTRATION.json").read_text()); jobs = jobs_of(out)
    plans = json.loads((out / "plans.json").read_text()); order = [p["plan_id"] for p in plans]
    fx = arm_calls(out, ARM); ct = arm_calls(out, CTRL)
    counts = {s: {} for s in (ARM, CTRL)}
    for j in jobs:
        if j["setting"] in counts: counts[j["setting"]][j["status"]] = counts[j["setting"]].get(j["status"], 0) + 1
    done = [p for p in order if p in fx]
    sp = [p for p in done if not (fx[p][1].get("gates") or {})]
    voids = [j["id"] for j in jobs if j["setting"] == ARM and j["status"] not in ("completed", "waiting", "running", "retrying")]
    world = [p for p in done if (fx[p][1].get("side", {}).get("caller_view_sync") or {}).get("mismatches") or FC.blocking(fx[p][1]["side"].get("caller_view") or {}, fx[p][1]["trace"].get("initial_state") or {})]
    hard = [p for p in sp if E.hard_hits(fx[p][1], "hard-gate-hit/2")]
    labels = [label_call(fx[p][1], fx[p][0]) for p in done if p not in sp] + [{"call": j["id"], "setting": ARM, "label": "pipeline", "gates": [j["status"]], "ids": [j["id"]], "needs_review": False} for j in jobs if j["setting"] == ARM and j["id"] in voids]
    n_plans = pre["plans"]["n"]; first = done[:10]; sp10 = [p for p in first if p in sp]
    es = {"after_plans": 10, "evaluated": len(first) >= 10, "rule": pre["early_stop"].get("rule") or f"stop when the c1 arm has <= {pre['early_stop']['stop_if_spotless_at_most']} of its first {pre['early_stop']['after_plans']} plans spotless", "spotless_first10": len(sp10), "triggered": len(first) >= 10 and len(sp10) <= pre["early_stop"]["stop_if_spotless_at_most"]}
    scratch = out / "_eval"; scratch.mkdir(exist_ok=True)
    m_fx = E.arm_metrics(out, "c1_arm", [fx[p] for p in done], scratch) if done else None
    pairs = sorted(set(fx) & set(ct)); m_ct = E.arm_metrics(out, "c1_ctrl", [ct[p] for p in pairs], scratch) if pairs else None
    m_fp = E.arm_metrics(out, "c1_paired", [fx[p] for p in pairs], scratch) if pairs else None
    q = E.criteria()["quality_floor"]; res = {}
    res["spotless_ge_0.90"] = {"value": f"{len(sp)}/{len(done)}", "rate": round(len(sp) / len(done), 3) if done else None, "need": f"{int(0.9 * n_plans + 0.9999)}/{n_plans}", "pass": len(done) >= n_plans and len(sp) >= int(0.9 * n_plans + 0.9999)}
    res["world_contradictions_0"] = {"value": len(world), "ids": world, "pass": not world and len(done) > 0}
    res["void_calls_0"] = {"value": len(voids), "ids": voids, "pass": not voids and len(done) > 0}
    res["hard_gate_hits_0"] = {"value": len(hard), "ids": hard, "definition": "hard-gate-hit/2", "pass": not hard and len(done) > 0}
    unl = [l["call"] for l in labels if l["label"] == "unlabelled"]
    res["failure_labelling_complete"] = {"non_spotless": len(labels), "unlabelled": unl, "needs_review": [l["call"] for l in labels if l["needs_review"]], "pass": not unl}
    if m_fx:
        pv = m_fx["plants"].get("rate_application_verified"); rb = m_fx["realism_hi"]
        res["quality_floor"] = {"application_verified_plants": pv, "plants_threshold": 0.889, "plants_pass": (pv or 0) >= 0.889, "core_inside": rb["core_inside"], "floor_core_inside": q["core_realism_not_worse"]["floor_inside_core"],
                                "core_pass": rb["core_inside"] >= q["core_realism_not_worse"]["floor_inside_core"], "pass": (pv or 0) >= 0.889 and rb["core_inside"] >= q["core_realism_not_worse"]["floor_inside_core"]}
    spent = sum(sum(E.cost_of(out, j).values()) for j in jobs)
    carried = 0.0                                                          # addendum 2: the voided attempt-1 spend (run/attempt1_defective) counts against the cap
    for f in (out / "attempt1_defective").glob("**/api_ledger.jsonl"):
        for l in f.read_text().splitlines():
            try: carried += json.loads(l).get("cost_usd") or 0.0
            except Exception: pass
    spent += carried
    complete = len(done) >= n_plans
    fails = [k for k, v in res.items() if not v["pass"]]
    tiers = None
    if pre.get("verdict_tiers"):                                                   # correctness-1 final: two-tier verdict (pre-registered 2026-12-04, before plan generation)
        t2 = pre["verdict_tiers"]["pass_with_filter"]; labs = [l["label"] for l in labels]
        tiers = {"spotless": len(sp), "n": n_plans, "point_estimate": round(len(sp) / len(done), 3) if done else None, "wilson_lower_bound_90": wilson_lb(len(sp), len(done)),
                 "pass": not fails and complete, "pass_with_filter": bool(complete and len(sp) >= t2["min_spotless"] and all(x in ("agent", "caller") for x in labs) and not world and not voids and not hard
                                                                          and all(l["label"] != "pipeline" for l in labels)),
                 "filter_checks": {"min_spotless": t2["min_spotless"], "labels_all_agent_or_caller": all(x in ("agent", "caller") for x in labs), "world": len(world), "void": len(voids), "pipeline_labels": sum(1 for x in labs if x == "pipeline"), "hard_gate_hits": len(hard)}}
    verdict = "STOPPED (early stop)" if es["triggered"] else (("PASS" if complete and not fails else "PASS-WITH-FILTER" if complete and tiers and tiers["pass_with_filter"] else "FAIL") if complete else "RUNNING")
    by_label = {}
    for l in labels: by_label[l["label"]] = by_label.get(l["label"], 0) + 1
    return {"version": "c1-status/1", "updated": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "prereg_sha256": hashlib.sha256((out / "C1_PREREGISTRATION.json").read_bytes()).hexdigest(),
            "plans_sha256": hashlib.sha256((out / "plans.json").read_bytes()).hexdigest(), "plans_done": f"{len(done)}/{n_plans}", "control_done": f"{len(ct)}/{(pre.get('arms') or {}).get(CTRL, {}).get('plans', 15) if isinstance((pre.get('arms') or {}).get(CTRL), dict) else 15}", "job_counts": counts, "spent_usd": round(spent, 4), "carried_spend_usd_attempt1": round(carried, 4),
            "cap_usd": float(pre["protocol"].get("cap_usd") or re.search(r"\$(\d+(?:\.\d+)?)", pre["protocol"]["budget"]).group(1)), "tiers": tiers, "early_stop": es, "criteria": res, "criteria_failed": fails, "failure_labels": by_label, "failed_calls": labels,
            "control": ({"paired_plans": len(pairs), "spotless": sum(1 for p in pairs if not (ct[p][1].get("gates") or {})), "fixes_arm_same_plans_spotless": sum(1 for p in pairs if not (fx[p][1].get("gates") or {}))} if pairs else None),
            "verdict": verdict}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["prereg", "status", "verdict"]); ap.add_argument("--out", required=True); ap.add_argument("--loop", type=int, default=0); ap.add_argument("--yaml", default=None); a = ap.parse_args()
    out = Path(a.out).expanduser()
    if a.cmd == "prereg":
        import yaml
        y = yaml.safe_load((REPO / (a.yaml or "registries/evaluation/correctness_1.yaml")).read_text()); (out / "C1_PREREGISTRATION.json").write_text(json.dumps(y, indent=1, ensure_ascii=False))
        print("sha256", hashlib.sha256((out / "C1_PREREGISTRATION.json").read_bytes()).hexdigest()); return
    while True:
        r = evaluate(out); (out / ("C1_STATUS.json" if a.cmd == "status" else "C1_VERDICT.json")).write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str))
        print(r["updated"], r["plans_done"], r["verdict"], "spent", r["spent_usd"], flush=True)
        if not a.loop or r["verdict"] in ("PASS", "PASS-WITH-FILTER", "FAIL", "STOPPED (early stop)"): break
        time.sleep(a.loop)


if __name__ == "__main__":
    main()
