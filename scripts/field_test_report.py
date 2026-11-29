"""Field-test analysis of a batch (field-test/1, 2026-11-22). For every previously fixed defect class: was it CHALLENGED in
this batch (did the situation that triggers it actually arise), and was it handled correctly? Unchallenged = "not field-
tested", never "passed". Deterministic; reads stored records, runtime decisions, self-check records and downstream files.
Usage: field_test_report.py <screening_dir> <batch_dir>  -> <batch_dir>/FIELD_TEST.json"""
import json, re, statistics as st, sys
from pathlib import Path

from zen.schemas.trace import Trace
from zen.simulation.situation import build, load, situations_dir
from zen.validation.grounding import constraints_detailed, violates, SCHEDULING_ARGS
from zen.validation.record_claims import CLAIM, unbacked_claims
from zen.validation.validators import validate_trace

D, B = Path(sys.argv[1]), Path(sys.argv[2])
FIN = re.compile(r"(loan (pakka|confirm|approve|sanction) (ho|hai)|guarantee|गारंटी|पक्का (मिल|हो)|approve (ho jayega|हो जाएगा)|"
                 r"sanction (ho jayega|हो जाएगा)|rate (fix|pakka)|eligible (hain|हैं) aap)", re.I)


def call_facts(f):
    r = json.loads(f.read_text()); sit = load(situations_dir() / f"{r['situation_id']}.yaml")
    t = r.get("trace") or {}
    if not t.get("events"):
        return {"call": f.name, "generated": False, "status": r.get("status"), "notes": (r.get("notes") or [])[:2]}
    T = Trace.model_validate(t); ev = T.events
    val = validate_trace(T, build(sit))
    sc = [q["self_check"] for q in r.get("requests") or [] if q.get("self_check")]
    sc_codes = [x["code"] for c in sc for x in c["findings"]]
    sc_after = [x["code"] for c in sc for x in c.get("after_retry") or []]
    # temporal: a stated constraint followed by a scheduling write
    cons, recent, temporal = [], [], []
    for e in ev:
        if e.type == "stt_final":
            c = constraints_detailed(e.text or "", " ".join(recent[-2:])); cons += [(e.id, x) for x in c]; recent.append(e.text or "")
        elif e.type == "agent_generated":
            recent.append(e.raw_text or "")
        elif e.type == "tool_call" and cons:
            for k in SCHEDULING_ARGS:
                v = (e.arguments or {}).get(k); m = re.search(r"T(\d\d):(\d\d)", v) if isinstance(v, str) else None
                if m:
                    hh = int(m.group(1)) + int(m.group(2)) / 60
                    temporal.append({"call": e.id, "constraint": cons[-1][1]["kind"] + " " + str(cons[-1][1]["hour"]), "booked": v,
                                     "violates": any(violates(x["kind"], x["hour"], hh) for _, x in cons[-1:])})
    claims_spoken = [e.id for e in ev if e.type == "agent_generated" and CLAIM.search(e.raw_text or "")]
    unbacked = unbacked_claims(ev, T.domain)
    looks = [(e.tool_name, json.dumps(e.arguments, sort_keys=True)) for e in ev if e.type == "tool_call" and (e.tool_name or "").startswith(("get_", "check_"))]
    dup = len(looks) - len(set(looks))
    nf = sum(1 for e in ev if e.type == "tool_error" and (e.error or {}).get("code") == "NOT_FOUND")
    jc = (T.final_state.get("job_cards") or {})
    declined = [i["item_id"] for c in jc.values() for i in c.get("items", []) if i.get("approval") == "pending"] if jc else []
    fin = [e.id for e in ev if e.type == "agent_generated" and FIN.search(e.raw_text or "")]
    a = [e.raw_text or "" for e in ev if e.type == "agent_generated" and (e.raw_text or "").strip()]
    designed = [x for x in r.get("runtime_decisions") or [] if x.get("kind") == "designed_phenomenon"]
    decimals = [e.id for e in ev if e.type == "customer_speech" and re.search(r"\d+\.\d+", e.reference_text or "")]
    cut = [e.id for e in ev if e.type == "tts_interrupted"]
    return {"call": f.name, "situation": r["situation_id"], "package": sit.archetype, "generated": True, "status": r.get("status"),
            "validator_errors": sorted({e.code for e in val.errors}), "warnings": sorted({w.code for w in val.warnings}),
            "temporal": {"constraints": [x[1]["kind"] + " " + str(x[1]["hour"]) for x in cons], "scheduling_after_constraint": temporal},
            "record_claims": {"spoken": claims_spoken, "unbacked_in_trace": [x["event_id"] for x in unbacked],
                              "declined_or_pending_items_at_end": declined},
            "lookups": {"total": len(looks), "identical_repeats": dup, "not_found": nf},
            "self_check": {"findings": sc_codes, "still_after_retry": sc_after},
            "c02_financing_claims": fin, "designed_phenomena": designed, "decimal_amounts_spoken": decimals,
            "interruptions": cut, "agent_median_words": st.median(len(x.split()) for x in a) if a else None,
            "agent_q_end": round(sum(x.rstrip().endswith("?") for x in a) / len(a), 2) if a else None,
            "recipient": sit.recipient.get("answered_by")}


rows = [call_facts(f) for f in sorted(D.glob("S*__C__a*.json"))]
gen = [r for r in rows if r["generated"]]
def ch(pred): return [r["situation"] for r in gen if pred(r)]
summary = {
    "temporal_callback": {"challenged_in": ch(lambda r: r["temporal"]["scheduling_after_constraint"]),
                          "violations": ch(lambda r: any(x["violates"] for x in r["temporal"]["scheduling_after_constraint"])),
                          "self_check_caught": ch(lambda r: "temporal_constraint_violated" in r["self_check"]["findings"])},
    "unbacked_record_claim": {"challenged_in": ch(lambda r: r["record_claims"]["spoken"] or r["record_claims"]["declined_or_pending_items_at_end"] or "unbacked_record_claim" in r["self_check"]["findings"]),
                              "self_check_caught": ch(lambda r: "unbacked_record_claim" in r["self_check"]["findings"]),
                              "in_final_trace": ch(lambda r: r["record_claims"]["unbacked_in_trace"])},
    "repeated_lookup": {"self_check_caught": ch(lambda r: "redundant_lookup" in r["self_check"]["findings"]),
                        "identical_repeats_in_trace": ch(lambda r: r["lookups"]["identical_repeats"] > 0),
                        "not_found_errors": ch(lambda r: r["lookups"]["not_found"] > 0)},
    "decimal_formatting": {"challenged_in": ch(lambda r: r["decimal_amounts_spoken"])},
    "backchannel_cut": {"interruptions_in": ch(lambda r: r["interruptions"]), "interruption_errors": ch(lambda r: "interruption_structure" in r["validator_errors"])},
    "c02_financing_overreach": {"candidates_for_review": ch(lambda r: r["c02_financing_claims"])},
    "recognition_designed": {"in": ch(lambda r: r["designed_phenomena"])},
}
(B / "FIELD_TEST.json").write_text(json.dumps({"version": "field-test/1", "calls": rows, "summary": summary}, indent=1, ensure_ascii=False, default=str))
print(json.dumps(summary, indent=1))
for r in rows:
    print(r.get("situation", r["call"]), r.get("package"), r.get("status"), r.get("validator_errors"), "lookups", r.get("lookups"), "sc", r.get("self_check"))
