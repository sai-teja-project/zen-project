"""author-pilot/1 comparison (aggregates only; never prints conversation text). Method W (8 pilot calls) against Method C:
(a) the hi10 calls on the SAME four packages (matched by workflow family), and (b) every realised Method C call on those
packages in ~/zen_experiments/screening-* (larger, but unmatched in date and engine version). Production agent-turn
reference: registries/linguistic/agent_turn_function_reference_v1.json. Usage: author_pilot_compare.py <pilot_dir> <out.json>"""
import glob, json, re, statistics as st, sys
from collections import Counter
from pathlib import Path

import yaml

from zen.evaluation.turn_function import classify

PILOT = Path(sys.argv[1]); OUTF = Path(sys.argv[2]); EXP = Path.home() / "zen_experiments"
REPO = Path(__file__).resolve().parents[1]
PKGS = ["AUT-ARCH-RSA-EXPIRED", "AUT-ARCH-SALES-EMI", "AUT-ARCH-RESCHEDULE", "AUT-ARCH-BILL-DISPUTE"]
SITDIR = REPO / "registries/domains/automotive/situations"
BACKCH = re.compile(r"^(हाँ|हां|जी|अच्छा|ठीक है|ok|okay|हम्म|hmm|haan|ji|achha)[\s।.!?]*$", re.I)


def arche(sid):
    p = SITDIR / f"{sid}.yaml"
    try:
        return yaml.safe_load(p.read_text()).get("archetype")
    except Exception:  # noqa: BLE001
        return None


def call_metrics(rec):
    ev = (rec.get("trace") or {}).get("events") or []
    gens = [i for i, e in enumerate(ev) if e["type"] == "agent_generated" and (e.get("raw_text") or "").replace("<end_call/>", "").strip()]
    agent = []
    for k, i in enumerate(gens):
        prev = gens[k - 1] if k else -1
        at = any(ev[j]["type"] in ("tool_result", "tool_error") for j in range(prev + 1, i))
        t = ev[i]["raw_text"].replace("<end_call/>", "").strip(); agent.append((t, classify(t, at, k == len(gens) - 1)))
    cust = [(e.get("reference_text") or "").strip() for e in ev if e["type"] == "customer_speech" and (e.get("reference_text") or "").strip()]
    first = next((e["type"] for e in ev if e["type"] in ("agent_generated", "customer_speech")), None)
    closure = next((n.split(":", 1)[1] for n in rec.get("notes") or [] if str(n).startswith("closure:")), None)
    return {"agent": agent, "cust": cust, "first_speaker": first, "ended_by": rec.get("ended_by"), "closure": closure,
            "turns": len(agent) + len(cust), "tools": sum(1 for e in ev if e["type"] == "tool_call"),
            "stt_errors": sum(1 for e in ev if e["type"] == "stt_final" and e.get("stt_errors")),
            "interruptions": sum(1 for e in ev if e["type"] == "barge_in"), "terminal": (rec.get("trace") or {}).get("terminal_state"),
            "validation_errors": (rec.get("validation") or {}).get("errors") or [], "replay_ok": (rec.get("replay") or {}).get("ok")}


def summarise(ms):
    A = [t for m in ms for t in m["agent"]]; C = [c for m in ms for c in m["cust"]]
    w = [len(t.split()) for t, _ in A]; cw = [len(c.split()) for c in C]
    fn = Counter(f for _, f in A)
    byf = {}
    for f in fn:
        ws = [len(t.split()) for t, g in A if g == f]
        byf[f] = {"n": len(ws), "median_words": st.median(ws), "q_end": round(sum(t.rstrip().endswith("?") for t, g in A if g == f) / len(ws), 3)}
    return {"calls": len(ms), "agent_turns": len(A),
            "agent_median_words": st.median(w) if w else None, "agent_p75_words": sorted(w)[int(.75 * (len(w) - 1))] if w else None,
            "agent_q_end": round(sum(t.rstrip().endswith("?") for t, _ in A) / max(1, len(A)), 3),
            "agent_over_30_words": round(sum(x > 30 for x in w) / max(1, len(w)), 3),
            "customer_turns": len(C), "customer_median_words": st.median(cw) if cw else None,
            "customer_asks_question": round(sum("?" in c for c in C) / max(1, len(C)), 3),
            "customer_backchannel_or_minimal": round(sum(bool(BACKCH.match(c)) or len(c.split()) <= 3 for c in C) / max(1, len(C)), 3),
            "turns_per_call_median": st.median([m["turns"] for m in ms]) if ms else None,
            "tools_per_call_median": st.median([m["tools"] for m in ms]) if ms else None,
            "calls_with_stt_error": sum(m["stt_errors"] > 0 for m in ms), "calls_with_interruption": sum(m["interruptions"] > 0 for m in ms),
            "ended_by": dict(Counter(m["ended_by"] for m in ms)), "closure": dict(Counter(m["closure"] for m in ms)),
            "terminal": dict(Counter(m["terminal"] for m in ms)),
            "calls_with_validation_errors": sum(bool(m["validation_errors"]) for m in ms),
            "replay_ok": sum(bool(m["replay_ok"]) for m in ms), "by_function": byf}


def ledger_cost(paths, stages=None):
    t = 0.0; tok = Counter()
    for p in paths:
        for l in Path(p).read_text().splitlines():
            if l.strip():
                x = json.loads(l)
                if stages and not any(s in (x.get("stage") or "") for s in stages):
                    continue
                t += x.get("cost_usd") or 0; tok["in"] += x.get("input_tokens") or 0; tok["out"] += x.get("output_tokens") or 0
    return round(t, 3), dict(tok)


out = {"version": "author-pilot-compare/1"}
# ---------------- W
W = []
for f in sorted((PILOT / "calls").glob("*__W__a1.json")):
    r = json.loads(f.read_text()); side = json.loads(f.with_suffix(".author.json").read_text())
    W.append((f, r, side))
wm = [call_metrics(r) for _, r, _ in W if (r.get("trace") or {}).get("events")]
out["W"] = summarise(wm)
out["W"]["attempts"] = len(W); out["W"]["status"] = dict(Counter(r.get("status") for _, r, _ in W))
# ---------------- C
hi10 = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(EXP / "screening-hi10-20261122/S*__C__a1.json")))]
hi10m = [r for r in hi10 if arche(r["situation_id"]) in PKGS and (r.get("trace") or {}).get("events")]
out["C_hi10_matched"] = summarise([call_metrics(r) for r in hi10m]); out["C_hi10_matched"]["situations"] = [r["situation_id"] for r in hi10m]
out["C_hi10_all"] = summarise([call_metrics(r) for r in hi10 if (r.get("trace") or {}).get("events")])
allc, seen = [], set()
for f in sorted(glob.glob(str(EXP / "screening-*/S*__C__a*.json"))):
    try:
        r = json.loads(Path(f).read_text())
    except Exception:  # noqa: BLE001
        continue
    key = (r.get("trace") or {}).get("trace_id")
    if r.get("status") == "realised" and key and key not in seen and arche(r["situation_id"]) in PKGS:
        seen.add(key); allc.append(r)
out["C_all_same_packages"] = summarise([call_metrics(r) for r in allc])
out["production_reference"] = json.loads((REPO / "registries/linguistic/agent_turn_function_reference_v1.json").read_text())["functions"]

# ---------------- W: integrity, designed -> realised -> qualified
elig = json.loads((PILOT / "ELIGIBILITY.json").read_text()) if (PILOT / "ELIGIBILITY.json").exists() else {}
ds = {d["record"]: d for d in json.loads((PILOT / "downstream/DOWNSTREAM_SUMMARY.json").read_text())} if (PILOT / "downstream/DOWNSTREAM_SUMMARY.json").exists() else {}
per = []
from zen.simulation.author_contracts import recheck
for f, r, side in W:
    d = ds.get(str(f), {}); final = recheck(r, side) if side.get("ir") else {}
    dcs = final.get("decision_checks") or []
    anchored_at_qualification = (side.get("recheck") or {}).get("anchors") or {}
    dsfull = next((json.loads(x.read_text()) for x in (PILOT / "downstream").glob(f"*{f.stem}__downstream.json")), {})
    exported = [c["sub_axis_id"] for c in dsfull.get("checkpoints", [])]
    tgt = side.get("targets", [None])[0]
    prov = final.get("provenance") or []
    tiers = Counter(a["tier"] for p in prov for a in p["args"].values())
    nargs = sum(len(p["args"]) for p in prov); okargs = sum(sum(a["ok"] for a in p["args"].values()) for p in prov)
    q = exported
    per.append({"call": f.stem, "package": side.get("package"), "target": tgt, "status": r.get("status"), "ended_by": r.get("ended_by"),
                "eligible": (elig.get(f.name) or {}).get("eligible"), "eligibility_reasons": (elig.get(f.name) or {}).get("reasons"),
                "validation_errors": (r.get("validation") or {}).get("errors"),
                "fabrication_calls_match": (side.get("fabrication") or {}).get("calls_match"),
                "replayed_results_match": (side.get("fabrication") or {}).get("replay_results_match"),
                "provenance_args_grounded": f"{okargs}/{nargs}", "provenance_tiers": dict(tiers),
                "identifier_failures": sum(len(p["identifier_failures"]) for p in prov),
                "anchored_at_qualification": sorted(anchored_at_qualification), "qualified_before_gate": d.get("qualified_sub_axes"), "leaks": len(side.get("leak_check") or []),
                "designed": [tgt], "author_annotated": [x["sub_axis"] for x in dcs],
                "realised": [x["sub_axis"] for x in dcs if x["realised"]],
                "failed_checks": {x["sub_axis"]: [k for k, v in x["checks"].items() if not v] for x in dcs if not x["realised"]},
                "not_realised_declared": side.get("not_realised"),
                "proposed": d.get("proposed"), "verified_deterministic": d.get("verified_deterministic"),
                "qualified": len(exported), "qualified_sub_axes": q, "target_qualified": tgt in q,
                "rejected_by_mutation": d.get("rejections"), "error": side.get("error")})
out["W_calls"] = per
out["W_funnel"] = {"designed": len(per), "author_annotated": sum(bool(p["author_annotated"]) for p in per),
                   "contract_realised": sum(p["target"] in p["realised"] for p in per),
                   "target_qualified": sum(p["target_qualified"] for p in per),
                   "all_qualified_items": sum(p["qualified"] or 0 for p in per),
                   "eligible_calls": sum(bool(p["eligible"]) for p in per)}
# ---------------- C (hi10 matched): designed -> realised -> qualified (frozen manifest A4)
real = json.loads((EXP / "hi10-20261122/REALISATION.json").read_text())
man = json.loads((EXP / "hi10-20261122/MANIFEST_hi10_A4.json").read_text())
tid2sit = {(r.get("trace") or {}).get("trace_id"): r["situation_id"] for r in hi10}
qual_by_sit = {}
for it in man["items"]:
    qual_by_sit.setdefault(tid2sit.get(it["source_trace_id"]), []).append(it["sub_axis"])
cf = []
for r in hi10m:
    k = f"{r['situation_id']}__C__a1.json"; rr = real.get(k) or {}
    tg = rr.get("intended") or []
    cf.append({"situation": r["situation_id"], "package": arche(r["situation_id"]), "designed": tg,
               "realised": [d["sub_axis"] for d in rr.get("designs", []) if d.get("realised")],
               "qualified_sub_axes": sorted(set(qual_by_sit.get(r["situation_id"], []))),
               "target_qualified": any(t in qual_by_sit.get(r["situation_id"], []) for t in tg)})
out["C_hi10_matched_calls"] = cf
out["C_hi10_matched_funnel"] = {"designed": len(cf), "realised": sum(bool(c["realised"]) for c in cf),
                                "target_qualified": sum(c["target_qualified"] for c in cf),
                                "all_qualified_items": sum(len(qual_by_sit.get(c["situation"], [])) for c in cf)}
# ---------------- cost
wl = PILOT / "api_ledger.jsonl"
out["cost"] = {"W_situation_synthesis": ledger_cost([wl], ["situation_synthesis"]), "W_generation": ledger_cost([wl], ["whole_call_author"]),
               "W_downstream": ledger_cost(glob.glob(str(PILOT / "downstream/api_ledger.jsonl"))),
               "C_hi10_generation_all10": ledger_cost(glob.glob(str(EXP / "screening-hi10-20261122/**/api_ledger.jsonl"), recursive=True)),
               "W_author_requests_per_call": [s.get("author_steps") for _, _, s in W]}
OUTF.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
print(json.dumps({k: v for k, v in out.items() if k in ("W_funnel", "C_hi10_matched_funnel", "cost")}, indent=1, default=str))
for k in ("W", "C_hi10_matched", "C_all_same_packages"):
    s = out[k]; print(k, {x: s[x] for x in ("calls", "agent_median_words", "agent_q_end", "agent_over_30_words", "customer_median_words",
                                             "customer_asks_question", "customer_backchannel_or_minimal", "turns_per_call_median")})
