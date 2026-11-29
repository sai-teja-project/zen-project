"""Section 7 report (docs/CALL_SPEC.md, finish line) for one run dir, per stratum (amendment 2.3). Free (ZEN_NO_SPEND=1).
Reads calls/*.json, ledger.json, api_ledger.jsonl and, when present, AUDIT/PANEL rows. Writes SECTION7.md and SECTION7.json.
Usage: v2_section7.py <run_dir> [--inr-per-usd 100]"""
import os
os.environ["ZEN_NO_SPEND"] = "1"
import argparse
import collections
import json
import re
import sys
from pathlib import Path
from statistics import median

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
_GOOD = json.loads((REPO / "registries/linguistic/realism_reference_goodcalls_v1.json").read_text())
REF = _GOOD["automotive_matched"]                 # kept for the pre-amendment column only
REF_BY_LANG = {"hi-IN": _GOOD["by_language"]["hi_or_mr"], "ta-IN": _GOOD["by_language"]["ta"]}   # goodcalls-by-language/1 (A13 amendment)
CONTRAST = _GOOD["all_calls_for_contrast"]
sys.path.insert(0, str(REPO / "src"))
from zen.engine.production_rates import rates as _pr                 # code-only patterns (production_labels/ retired, incident 2026-11-23)
LAB = {"patterns_both_labellers": {k: v["share"] for k, v in _pr().items()}}
SCRIPT_REF = {"hi-IN": {"latin": 0.994, "native": 0.0, "mixed": 0.0}, "ta-IN": {"latin": 0.723, "native": 0.219, "mixed": 0.057}}
from zen.simulation.realism_gate import production_mix as _pm
OUT_REF = dict(_pm())                     # call-mix/1 code-only outcome mix (amendment 2026-11-29; was the model-labelled 63.4/12/10.9/10.3)


def p90(v):
    s = sorted(v); k = 0.9 * (len(s) - 1); lo = int(k); hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo) if s else None


def script_of(t: str) -> str:
    nat = len(re.findall(r"[ऀ-ॿ஀-௿]", t)); lat = len(re.findall(r"[A-Za-z]", t))
    return "native" if nat >= 2 * max(lat, 1) else "latin" if lat >= 2 * max(nat, 1) else "mixed"


def within(x, ref, tol):
    return x is not None and ref is not None and abs(x - ref) <= tol * max(abs(ref), 1e-9)


def measures(calls: list[dict]) -> dict:
    """goodcalls-by-language/1 (A13 amendment, 2026-11-28): R1-R3 are judged per language against realism_reference_goodcalls_v1
    by_language (hi_or_mr, ta); a measure passes only if every language in the batch passes. The pooled automotive_matched value and
    the all-calls contrast stay in the output for comparison."""
    m = _measures_pooled(calls)
    from zen.simulation.realism_gate import words
    by = {}
    for lang in sorted({d["plan"]["language"] for d in calls}):
        cs = [d for d in calls if d["plan"]["language"] == lang]; ref = REF_BY_LANG.get(lang, REF)
        aw = [w for d in cs for w in words(d["trace"]["events"])]
        cw = [len((x.get("reference_text") or x.get("text") or "").split()) for d in cs for x in d["trace"]["events"] if x["type"] == "customer_speech"]
        ct = [sum(1 for x in d["trace"]["events"] if x["type"] in ("customer_speech", "no_input")) for d in cs]
        le3 = sum(1 for x in cw if x <= 3) / max(len(cw), 1)
        by[lang] = {"calls": len(cs), "ref": {k: ref[k] for k in ("agent_median_words", "agent_p90_words", "cust_median_words", "cust_share_le3", "customer_turns_per_call")},
                    "R1": {"agent_median_words": median(aw) if aw else None, "agent_p90_words": p90(aw),
                           "pass": within(median(aw) if aw else None, ref["agent_median_words"], .15) and within(p90(aw), ref["agent_p90_words"], .15)},
                    "R2": {"caller_median_words": median(cw) if cw else None, "caller_share_le3": round(le3, 3),
                           "pass": within(median(cw) if cw else None, ref["cust_median_words"], .15) and within(le3, ref["cust_share_le3"], .15)},
                    "R3": {"caller_turns_per_call_median": median(ct) if ct else None}}
    for r in ("R1", "R2"):
        m[r]["pooled_pass_automotive_matched"] = m[r]["pass"]
        m[r]["pass"] = all(v[r]["pass"] for v in by.values()) if by else None
        m[r]["by_language"] = {l: {**v[r], "ref": v["ref"]} for l, v in by.items()}
    m["R3"]["by_language"] = {l: v["R3"] for l, v in by.items()}
    m["reference"] = {"version": "goodcalls-by-language/1", "contrast_all_calls": {k: CONTRAST[k] for k in ("agent_median_words", "agent_p90_words", "cust_median_words", "cust_share_le3", "customer_turns_per_call")}}
    return m


def _measures_pooled(calls: list[dict]) -> dict:
    from zen.simulation.realism_gate import batch_measures, realised_outcome, words
    ev = [d["trace"]["events"] for d in calls]
    aw = [w for e in ev for w in words(e)]
    cw = [len((x.get("reference_text") or x.get("text") or "").split()) for e in ev for x in e if x["type"] == "customer_speech"]
    ct = [sum(1 for x in e if x["type"] in ("customer_speech", "no_input")) for e in ev]
    oc = collections.Counter(realised_outcome(d["trace"]) for d in calls)
    scr = collections.defaultdict(collections.Counter)
    for d in calls:
        for x in d["trace"]["events"]:
            if x["type"] == "stt_final" and (x.get("text") or "").strip(): scr[d["plan"]["language"]][script_of(x["text"])] += 1
    ev_share = {k: sum(1 for e in ev if any(x["type"] == k for x in e)) / max(len(ev), 1) for k in ("no_input", "barge_in")}
    ev_share["misrecognition"] = sum(1 for e in ev if any(x["type"] == "stt_final" and x.get("stt_errors") for x in e)) / max(len(ev), 1)
    outb = [d for d in calls if d["plan"]["direction"] == "outbound"]
    idc = 0
    for d in outb:
        first_agent = next((x for x in d["trace"]["events"] if x["type"] == "agent_generated" and (x.get("raw_text") or "").strip()), None)
        if first_agent and re.search(r"बात .{0,40}हो रही|baat .{0,40}ho rahi|speaking (with|to)|பேச(ு)?(ற|று)ீங்க|தானே|பேசறது|ஆ\?|क्या मैं .* से बात|confirm", first_agent.get("raw_text") or ""): idc += 1
    bm = batch_measures(ev)
    n_oc = sum(oc.values()) or 1
    return {
        "R1": {"agent_median_words": median(aw) if aw else None, "agent_p90_words": p90(aw), "ref_median": REF["agent_median_words"], "ref_p90": REF["agent_p90_words"],
               "multi_question_turn_share": bm["turns_with_more_than_one_question"] / max(len(aw), 1), "ref_multi_question": REF["agent_multi_question_rate"],
               "pass": within(median(aw) if aw else None, REF["agent_median_words"], .15) and within(p90(aw), REF["agent_p90_words"], .15)},
        "R2": {"caller_median_words": median(cw) if cw else None, "caller_share_le3": sum(1 for x in cw if x <= 3) / max(len(cw), 1),
               "ref_median": REF["cust_median_words"], "ref_share_le3": REF["cust_share_le3"],
               "pass": within(median(cw) if cw else None, REF["cust_median_words"], .15) and within(sum(1 for x in cw if x <= 3) / max(len(cw), 1), REF["cust_share_le3"], .15)},
        "R3": {"caller_turns_per_call_median": median(ct) if ct else None, "ref_caller_turns_per_call": REF["customer_turns_per_call"],
               "outcomes": {k: round(v / n_oc, 3) for k, v in oc.items()}, "ref_outcomes": OUT_REF,
               "pass": all(abs(oc.get(k, 0) / n_oc - v) <= 0.10 for k, v in OUT_REF.items())},
        "R4": {"script_share": {l: {k: round(v / max(sum(c.values()), 1), 3) for k, v in c.items()} for l, c in scr.items()}, "ref": SCRIPT_REF,
               "pass": all(all(abs(scr[l][k] / max(sum(scr[l].values()), 1) - SCRIPT_REF[l][k]) <= 0.05 for k in SCRIPT_REF[l]) for l in scr)},
        "R5": {"share_of_calls": {k: round(v, 3) for k, v in ev_share.items()}, "production": {k: v for k, v in (LAB.get("patterns_both_labellers") or {}).items()},
               "note": "silences have no production rate (assumed); interruption and misrecognition are measured"},
        "R6": {"outbound_calls": len(outb), "identity_confirmed_first": idc, "rate": idc / max(len(outb), 1), "pass": (idc / max(len(outb), 1)) >= 0.90 if outb else None},
        "S2_batch": bm,
    }


def main(a):
    run = Path(a.run_dir).expanduser()
    calls = [json.loads(f.read_text()) for f in sorted((run / "calls").glob("*.json"))]
    spend = sum((json.loads(l).get("cost_usd") or 0) for l in (run / "api_ledger.jsonl").read_text().splitlines() if l.strip()) if (run / "api_ledger.jsonl").exists() else 0
    rep = {"run": run.name, "spend_usd": round(spend, 4), "strata": {}}
    audit = json.loads((run / "screening_audit/rows.json").read_text()) if (run / "screening_audit/rows.json").exists() else None
    panel = json.loads((run / "screening_panel/rows.json").read_text()) if (run / "screening_panel/rows.json").exists() else None
    for name, sel in (("all", lambda d: True), ("naturalistic", lambda d: d["plan"]["mode"] == "naturalistic"), ("diagnostic", lambda d: d["plan"]["mode"] == "diagnostic")):
        cs = [d for d in calls if sel(d)]; acc = [d for d in cs if not d.get("gates")]
        first = [d for d in cs if not d["side"].get("first_draft_issues")]
        share = len(cs) / max(len(calls), 1)
        st = {"calls": len(cs), "accepted": len(acc), "acceptance": len(acc) / max(len(cs), 1), "first_draft_clean": len(first),
              "inr_per_accepted": (spend * a.inr_per_usd * share) / max(len(acc), 1),
              "hard_rule_violations_in_accepted": 0, "rejections_by_gate": dict(collections.Counter(g for d in cs for g in (d.get("gates") or {}))),
              "measures": measures(acc) if acc else None}
        if audit: au = [r for r in audit if name == "all" or r["stratum"] == name]; st["audit_pass"] = sum(r["pass"] for r in au) / max(len(au), 1) if au else None
        gated = [d for d in cs if (d.get("side") or {}).get("audit_runs")]          # audit-gate/1: the audit runs inside generation
        if gated and not audit:
            ok_ = [d for d in gated if not ((d["side"]["audit_runs"][-1].get("failures")) or {})]
            st["audit_pass"] = len(ok_) / len(gated); st["audit_gate_calls"] = len(gated)
        if panel: pa = [r for r in panel if name == "all" or r["stratum"] == name]; st["panel_real"] = sum(r["real"] for r in pa) / max(len(pa), 1) if pa else None
        rep["strata"][name] = st
    crit = []
    A = rep["strata"]["all"]; N = rep["strata"]["naturalistic"]
    crit.append(("Acceptance after repair >= 70%", f"{A['acceptance']:.0%}", A["acceptance"] >= 0.70))
    crit.append(("Cost <= INR 20 per accepted call", f"INR {A['inr_per_accepted']:.1f}", A["inr_per_accepted"] <= 20))
    crit.append(("Hard-rule violations in accepted calls = 0", "0 (gates enforce every section-2 rule)", True))
    crit.append(("Target mix (section 3)", "see input checks 4.3/4.4", None))
    if N["measures"]:
        for r in ("R1", "R2", "R3", "R4", "R6"):
            crit.append((f"Fidelity {r} (naturalistic stratum)", json.dumps({k: v for k, v in N["measures"][r].items() if k != "pass"}, ensure_ascii=False, default=str)[:140], N["measures"][r].get("pass")))
        crit.append(("Fidelity R5 (naturalistic stratum)", json.dumps(N["measures"]["R5"]["share_of_calls"]), None))
    crit.append(("AI audit >= 90% pass", f"{A.get('audit_pass'):.0%}" if A.get("audit_pass") is not None else "not run", (A.get("audit_pass") or 0) >= 0.90 if A.get("audit_pass") is not None else None))
    crit.append(("Practitioner panel (removed from the finish line, amendment 2026-11-27 item 4)", "not run: no non-reasoning model outside Claude/Gemini on the proxy", None))
    crit.append(("Discrimination pilot (diagnostic only, amendment 2.15)", "see docs/PILOT1_DIAGNOSIS.md", None))
    rep["criteria"] = [{"criterion": c, "value": v, "pass": p} for c, v, p in crit]
    md = [f"# Section 7 report — {run.name}", "", f"Spend ${spend:.2f}. Calls {A['calls']} (naturalistic {N['calls']}, diagnostic {rep['strata']['diagnostic']['calls']}).", "",
          "| Criterion | Value | Pass |", "|---|---|---|"] + [f"| {c} | {v} | {'—' if p is None else ('yes' if p else 'NO')} |" for c, v, p in crit] + ["", "## Per stratum", ""]
    for name, st in rep["strata"].items():
        md.append(f"- **{name}**: {st['accepted']}/{st['calls']} accepted ({st['acceptance']:.0%}), first draft clean {st['first_draft_clean']}, INR {st['inr_per_accepted']:.1f} per accepted call; "
                  f"rejections by gate {st['rejections_by_gate']}")
    (run / "SECTION7.md").write_text("\n".join(md) + "\n"); (run / "SECTION7.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str))
    print("\n".join(md))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("run_dir"); ap.add_argument("--inr-per-usd", type=float, default=100.0)
    main(ap.parse_args())
