"""GOLD-T4 report (owner 2026-11-30; no model calls). Criteria fixed before the run (docs/GOLD_T4.md):
  1  >= 9 of 12 spotless
  2  Hindi agent p90 <= 47 (ref2/2 hi/automotive upper CI)
  3  Hindi question-ending rate within the ref2/2 range (0.534-0.623), interval overlap
  4  protected-question invariant green;  5  caller-view invariant green
Tamil report-only. Offers and other batch statistics are reported with their production gaps, not pass/fail. Batch intervals: REF-2's
conservative method for <= 10 calls per language (owner, GOLD-T3 setup).
Also: every adjudicated flag with its outcome; errors by source (agent / caller / gate / adjudicator / engine); GOLD-T2 / T3 / T4 side by
side; an export of 20 adjudicated flags with the agent-visible context for a native-speaker review.
Usage: gold_t4_report.py <gold_t4_run> <gold_t3_run> <gold_t2_run> <out.json>"""
import json, sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
import gold_t3_report as T3  # noqa: E402


def criteria(run: Path) -> dict:
    from ref2_gold_t2 import turns_of
    from zen.evaluation import ref2_metrics as M
    ref = json.loads((REPO / "registries/linguistic/production_aggregates/ref2_reference_v2.json").read_text())
    assert ref.get("version") == "ref2/2", "GOLD-T4 criteria are fixed on ref2/2"
    R = ref["reference"]["hi"]["stats"]
    cs = T3.calls(run); pl = T3.plans(run) or sorted(cs); b = T3.bundle(run); inv = {x["id"]: x for x in b.get("invariants") or []}
    spot = [p for p in pl if p in cs and not cs[p].get("gates") and (cs[p].get("side") or {}).get("audit_runs")
            and not any(a.get("failures") for a in cs[p]["side"]["audit_runs"])]
    hi = [d for d in cs.values() if d["plan"]["language"].startswith("hi")]; fh = [M.features(turns_of(d["trace"])) for d in hi]
    g = M.aggregate(fh, 1000)["stats"] if fh else {}; nh = len(fh)
    p90_calls = [x for x in (M._pct([w for ws in f["agent_words"].values() for w in ws], 0.9) for f in fh) if x is not None]
    b2, m2 = T3.batch_band(g["agent_words.all.p90"], nh, p90_calls) if g else (None, None)
    b3, m3 = T3.batch_band(g["question_ending_rate"], nh) if g else (None, None)
    qr = R["question_ending_rate"]
    c = {"1_spotless": {"value": f"{len(spot)}/12", "spotless": spot, "pass": len(spot) >= 9},
         "2_hindi_agent_p90_le_47": {"value": (g.get("agent_words.all.p90") or {}).get("value"), "interval": b2, "interval_method": m2, "limit": 47,
                                     "pass": bool(g) and b2[0] <= 47},
         "3_hindi_question_rate_in_ref2_2_range": {"value": (g.get("question_ending_rate") or {}).get("value"), "interval": b3, "interval_method": m3,
                                                  "production": [qr["value"], qr["ci95"]],
                                                  "pass": bool(g) and not (b3[1] < qr["ci95"][0] or qr["ci95"][1] < b3[0])},
         "4_protected_questions": {"value": inv.get("no_rewrite_removed_protected_question"), "pass": bool((inv.get("no_rewrite_removed_protected_question") or {}).get("ok"))},
         "5_caller_view": {"value": inv.get("caller_view_eq_sandbox"), "pass": bool((inv.get("caller_view_eq_sandbox") or {}).get("ok"))
                           and all((d.get("side") or {}).get("caller_view") for d in cs.values())}}
    c["verdict"] = {"per_criterion": {k: ("PASS" if v["pass"] else "FAIL") for k, v in c.items() if isinstance(v, dict) and "pass" in v}}
    c["verdict"]["overall"] = "PASS" if all(x == "PASS" for x in c["verdict"]["per_criterion"].values()) else "FAIL"
    gaps = {}
    for k in ("unprompted_offer_rate", "consent_back_to_back_rate", "q_kind_rate.check_in", "caller_words.all.median", "agent_words.all.median",
              "stt_script_share.latin", "stt_script_share.native", "call_length_turns.median"):
        if k in g and k in R: gaps[k] = {"gold_t4_hindi": g[k]["value"], "production": R[k]["value"], "production_ci95": R[k].get("ci95"),
                                         "gap": round(g[k]["value"] - R[k]["value"], 3) if isinstance(g[k]["value"], (int, float)) else None}
    c["reported_batch_statistics_hindi"] = gaps
    return c


def flags(run: Path) -> list[dict]:
    out = []
    for pid, d in T3.calls(run).items():
        for a in (d.get("side") or {}).get("adjudications") or []:
            out.append({"call": pid, "language": d["plan"]["language"][:2], "stage": a.get("stage"), "where": a.get("attempt_id") or a.get("event"),
                        "gate": a.get("gate"), "message": a.get("message"), "tally": a.get("tally"), "majority": a.get("majority"),
                        "decision": a.get("decision"), "reasons": [v.get("reason") for v in a.get("votes") or []], "evidence": a.get("evidence")})
    return out


def sources(run: Path) -> dict:
    """final rejections by source: gate (deterministic), adjudicator-confirmed (agent), audit, caller, engine."""
    out = Counter(); per = {}
    cs = T3.calls(run)
    for p in T3.plans(run) or sorted(cs):
        d = cs.get(p)
        if d is None: per[p] = "engine (not generated)"; out["engine"] += 1; continue
        g = d.get("gates") or {}; s = d.get("side") or {}
        adj = s.get("adjudications") or []
        kept = [a for a in adj if a.get("decision") == "keep" and a.get("stage") == "end-of-call"]          # kept at the end of the call
        pf_ = s.get("per_turn_failed") or {}
        stop_kept = [a for a in adj if a.get("decision") == "keep" and a.get("stage") == "per-turn" and a.get("turn") == pf_.get("turn")]
        if not g:
            per[p] = "spotless" if s.get("audit_runs") and not any(x.get("failures") for x in s["audit_runs"]) else "gate-clean, not audited"; continue
        if "audit" in g: src = "audit"
        elif "per_turn" in g:
            pf = s.get("per_turn_failed") or {}
            src = "caller (per-turn stop)" if pf.get("role") != "agent" else ("adjudicator-confirmed (per-turn stop)" if stop_kept else "gate (deterministic, per-turn stop)")
        elif kept: src = "adjudicator-confirmed"
        else: src = "gate (deterministic)"
        per[p] = f"{src}: {', '.join(sorted(g))}"; out[src] += 1
    return {"by_source": dict(out), "per_call": per}


def export(fl: list[dict], dst: Path, n: int = 20) -> int:
    """20 adjudicated flags (all kept ones first, then cleared ones, spread over calls) with the agent-visible evidence."""
    kept = [f for f in fl if f["decision"] == "keep"]; clr = [f for f in fl if f["decision"] != "keep"]
    pick, seen = list(kept[:n]), Counter(f["call"] for f in kept[:n])
    for f in sorted(clr, key=lambda f: seen[f["call"]]):
        if len(pick) >= n: break
        pick.append(f); seen[f["call"]] += 1
    with open(dst.with_suffix(".jsonl"), "w", encoding="utf-8") as fh:
        for i, f in enumerate(pick, 1): fh.write(json.dumps({"item": i, **f}, ensure_ascii=False) + "\n")
    md = ["# Native-speaker review: adjudicated flags (GOLD-T4)", "",
          "For each item: read the AGENT-VISIBLE CONTEXT, then answer whether the flagged turn really has the error the check describes "
          "(REAL ERROR) or the check misfired (FALSE POSITIVE). The adjudicator's decision is shown after the context; please judge before reading it.", ""]
    for i, f in enumerate(pick, 1):
        md += [f"## Item {i}: {f['call']} ({f['language']}) · {f['stage']} {f['where']} · check `{f['gate']}`", "", "```", f["evidence"] or "(no evidence recorded)", "```", "",
               "Your verdict: REAL ERROR / FALSE POSITIVE · comment: ______", "",
               f"<details><summary>adjudicator decision</summary>{f['majority']} ({f['tally']}); reasons: {' | '.join(r or '' for r in f['reasons'])}</details>", ""]
    dst.with_suffix(".md").write_text("\n".join(md), encoding="utf-8")
    return len(pick)


def side_by_side(t2: Path, t3: Path, t4: Path) -> dict:
    out = {}
    for name, run in (("gold_t2", t2), ("gold_t3", t3), ("gold_t4", t4)):
        cs = T3.calls(run); pl = T3.plans(run) or sorted(cs)
        spot = [p for p in pl if p in cs and not cs[p].get("gates") and (cs[p].get("side") or {}).get("audit_runs")
                and not any(a.get("failures") for a in cs[p]["side"]["audit_runs"])]
        led = run / "api_ledger.jsonl"
        spend = round(sum((json.loads(l).get("cost_usd") or 0) for l in open(led)), 2) if led.exists() else None
        pt = sum(1 for d in cs.values() for a in (d.get("side") or {}).get("turn_attempts") or [] if a.get("role") == "agent" and a.get("gates"))
        out[name] = {"spotless": f"{len(spot)}/12", "spotless_calls": spot, "generated": len(cs), "per_turn_agent_rejections": pt,
                     "adjudicated_flags": sum(len((d.get("side") or {}).get("adjudications") or []) for d in cs.values()), "spend_usd": spend}
    return out


def main(t4: Path, t3: Path, t2: Path, dst: Path) -> dict:
    fl = flags(t4)
    rep = {"criteria": criteria(t4), "flags": fl,
           "flag_summary": {"n": len(fl), "kept": sum(1 for f in fl if f["decision"] == "keep"), "cleared": sum(1 for f in fl if f["decision"] == "clear"),
                            "by_gate": dict(Counter(f"{f['gate']}: {f['decision']}" for f in fl))},
           "sources": sources(t4), "plants": {"gold_t4": T3.plants(t4), "gold_t3": T3.plants(t3), "gold_t2": T3.plants(t2)},
           "caller_adherence": T3.adherence(t4), "side_by_side": side_by_side(t2, t3, t4),
           "drift_check": json.loads((t4 / "DRIFT_CHECK.json").read_text()) if (t4 / "DRIFT_CHECK.json").exists() else None}
    rep["export_items"] = export(fl, t4 / "native_review_export")
    dst.write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str))
    return rep


if __name__ == "__main__":
    r = main(*(Path(x).expanduser() for x in sys.argv[1:5]))
    print("VERDICT", json.dumps(r["criteria"]["verdict"]))
    print("flags", json.dumps(r["flag_summary"], ensure_ascii=False)); print("sources", json.dumps(r["sources"]["by_source"]))
    print("side by side", json.dumps(r["side_by_side"])); print("drift", (r["drift_check"] or {}).get("recall"), (r["drift_check"] or {}).get("specificity"))
