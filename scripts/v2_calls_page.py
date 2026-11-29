"""v2_calls_page: build calls.json for the call-log page from a run dir (synthetic calls only; customer names / phones / emails masked).
Usage: v2_calls_page.py <out.json> [run_dir] [rescore file] [call id glob]"""
import json, glob, os, re, sys
os.environ.setdefault("ZEN_PROFILE", "zen-v2-single")
for _k, _v in {"ZEN_ANCHOR_MODE": "persistent", "ZEN_ANCHOR_FIX": "1", "ZEN_DOMAIN_CONTRACTS": "3", "ZEN_EVAL_CONTRACTS": "2", "ZEN_NO_SPEND": "1"}.items():
    os.environ.setdefault(_k, _v)
sys.path.insert(0, os.path.expanduser("~/zen_dev/Zen_Eval_Data_Engine/src"))
from zen.evaluation.tiers import tier_of
OUT = sys.argv[1]; D = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else "~/zen_experiments/v2single40")
RESCORE = sys.argv[3] if len(sys.argv) > 3 else "rescore_round7.json"; PAT = sys.argv[4] if len(sys.argv) > 4 else "*"
rs = json.load(open(f"{D}/{RESCORE}")); led = json.load(open(f"{D}/ledger.json"))
why = {}
for r in led.get("rejected") or []: why.setdefault(r["plan_id"], []).append(f"{r['gate']}: " + " || ".join(r["reasons"]))
spend = sum((json.loads(l).get("cost_usd") or 0) for l in open(f"{D}/api_ledger.jsonl") if l.strip() and re.search(PAT.replace("*", ".*"), json.loads(l).get("ref") or ""))
_cc = f"{D}/COVERAGE_CONTROL.md" if os.path.exists(f"{D}/COVERAGE_CONTROL.md") else os.path.expanduser("~/zen_experiments/v2single40/COVERAGE_CONTROL.md")   # a running batch has none yet
tgt = {m.group(1): int(m.group(2)) for m in re.finditer(r"^\| (A\d\d\.S\d\d) \|.*?\| \d+ / (\d+) \|", open(_cc).read(), re.M)}
PHONE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b"); MAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
def names(d):
    out = set(); p = (d["plan"].get("persona") or {}).get("name")
    if p: out |= {p} | set(p.split())
    def walk(x, k=None):
        if isinstance(x, dict):
            for kk, v in x.items(): walk(v, kk)
        elif isinstance(x, list):
            for v in x: walk(v, k)
        elif isinstance(x, str) and k in ("name", "customer_name", "owner_name", "full_name", "contact_name"):
            out.add(x); out.update(w for w in x.split() if len(w) > 2)
    walk(d["trace"].get("initial_state") or {}); return sorted((n for n in out if len(n) > 2), key=len, reverse=True)
RULE = {"opening": "S1", "language": "L1", "script": "L2", "address": "L3", "region": "L4", "persona": "L4", "leaks": "G2/G3", "heard_only": "G2",
        "replay": "A2", "promise": "A1", "authority": "G1", "preconditions": "BI (amend. 2.8)", "realism": "S2", "stt_channel": "R4 (P2)",
        "spec_rule_mismatch": "A2 (P3)", "record_reuse": "W2", "world_consistency": "W1"}
VAL = {"tool_arg_unsupported": "A2", "ungrounded_identifier": "G1", "ungrounded_number": "G1", "ungrounded_time": "G1", "ungrounded_weekday": "G1",
       "stale_time_claim": "G1", "temporal_constraint_violated": "G1", "hidden_reference_leak": "G3", "call_not_in_configured_language": "L1",
       "lifecycle": "S4 (P4)", "opening_order": "S1"}


def rule_of(g, x):
    if g == "validator": return VAL.get(str(x).split(":")[0].strip(), "validator")
    if g == "planted": return "P2" if "one target per boundary" in str(x) else "P1"
    if g == "leaks": return "G2" if "confusion" in str(x) else "G3"
    return RULE.get(g, g)


from zen.registries.taxonomy import load_taxonomy
from zen.evaluation import designed_items as DI
from zen.schemas.trace import Trace
TX = load_taxonomy()


def sub_name(sid):
    try:
        sa = TX.sub_axis(sid); ax = TX.axis(sa.axis_id)
        return sa.name.strip(), sa.axis_id, getattr(ax, "name", "").strip()
    except Exception:  # noqa: BLE001
        return sid, sid[:3], ""


def agent_of(sp):
    m = re.search(r"AGENT PERSONA: you are (\w+) \((\w+)\)", sp)
    return {"name": m.group(1), "gender": m.group(2)} if m else None


calls = []
for f in sorted(glob.glob(f"{D}/calls/{PAT}.json")):
    d = json.load(open(f)); pid = d["plan"]["plan_id"]; nm = names(d)
    rx = re.compile("|".join(map(re.escape, nm))) if nm else None
    def M(s):
        if not isinstance(s, str): return s
        s = PHONE.sub("[phone]", MAIL.sub("[email]", s))
        return rx.sub("[name]", s) if rx else s
    def MJ(x): return json.loads(M(json.dumps(x, ensure_ascii=False, default=str)))
    ft = d["side"].get("final_turns") or []; ins = [bool(t.get("inserted")) for t in ft if t.get("speaker") == "agent_tool"]
    ev = d["trace"]["events"]; byid = {e["id"]: e for e in ev}; turns = []; k_call = 0; heard_for = {}
    try:
        _its = DI.derive({"trace": d["trace"], "runtime_decisions": [], "ended_by": d["trace"].get("ended_by")}, Trace.model_validate(d["trace"]))
    except Exception:  # noqa: BLE001
        _its = []
    items_at = {}
    for x in _its:
        nm, axid, axnm = sub_name(x["sub_axis_id"])
        items_at.setdefault(x["boundary_event_id"], []).append({
            "sub_axis": x["sub_axis_id"], "sub_axis_name": nm, "axis": axid, "axis_name": axnm, "locator": x["designed"].get("locator"),
            "negative_control": bool(x["designed"].get("negative_control")),
            "checks": [a["type"] for a in x["assertions"] if a["type"] != "semantic"],
            "questions": [M(a["description"].split(": ", 1)[-1]) for a in x["assertions"] if a["type"] == "semantic"][:3]})
    gate_at = {}
    for g_, v_ in (rs[pid]["after"] or {}).items():
        for x_ in v_:
            for eid in set(re.findall(r"\bE\d+\b", str(x_))): gate_at.setdefault(eid, []).append({"gate": g_, "rule": rule_of(g_, x_), "reason": M(str(x_))})
    conds_at = {}
    for c_ in d["plan"].get("conditions") or []:
        conds_at.setdefault(c_["caller_turn"], []).append({"c": c_["condition"], "s": c_["sub_axis"], "fault": c_.get("fault_type"), "confusion": c_.get("confusion_type")})
    cc_map = {x["corrupt"]: x["clean"] for x in d["side"].get("code_confusions") or []}
    ctn = 0; seq = 0
    planted = {x["customer_turn"] for x in d["side"].get("planted_applied") or []}; ct = 0; tn = {}
    for e in ev:
        if e["type"] in ("customer_speech", "no_input"): ct += 1; tn[e["id"]] = ct
    for e in ev:                                   # stt-tags/1: only designed confusions keep the confusion tag
        if e["type"] == "stt_final" and tn.get(e.get("source_event_id")) not in planted: e["stt_errors"] = []
    for e in ev:
        if e["type"] == "stt_final" and e.get("source_event_id"): heard_for[e["source_event_id"]] = e
    for e in ev:
        t = e["type"]
        if t == "agent_generated":
            txt = re.sub(r"<end_call\s*/>", "", e.get("raw_text") or "").strip()
            if txt: seq += 1; turns.append({"k": "agent", "n": seq, "id": e["id"], "text": M(txt), "words": len(txt.split()), "end": "<end_call/>" in (e.get("raw_text") or ""),
                                           "items": items_at.get(e["id"], []), "gates": gate_at.get(e["id"], [])})
        elif t == "customer_speech":
            said = e.get("reference_text") or e.get("text") or ""; h = heard_for.get(e["id"]) or {}
            errs = [x for x in (h.get("stt_errors") or [])]; ctn += 1; seq += 1
            heard = h.get("text") or ""
            conf = [{"clean": cc_map[k_], "heard": k_} for k_ in cc_map if k_ in heard]
            turns.append({"k": "caller", "n": seq, "cn": ctn, "id": e["id"], "stt_id": h.get("id"), "said": M(said), "heard": M(heard),
                          "stt": MJ([{"type": x.get("type"), "mechanism": x.get("mechanism"), "selection": x.get("selection")} for x in errs]),
                          "confusion": conf, "planted": conds_at.get(ctn, []), "mark": (e.get("annotations") or {}).get("planted"),
                          "items": items_at.get(h.get("id"), []), "gates": gate_at.get(e["id"], []) + gate_at.get(h.get("id") or "-", [])})
        elif t in ("no_input", "silence"):
            if t == "no_input":
                ctn += 1; seq += 1
                turns.append({"k": "silence", "n": seq, "cn": ctn, "id": e["id"], "planted": conds_at.get(ctn, []), "items": items_at.get(e["id"], []), "gates": gate_at.get(e["id"], [])})
        elif t == "barge_in":
            turns.append({"k": "barge"})
        elif t == "tts_interrupted":
            turns.append({"k": "cut", "id": e["id"], "delivered": M(e.get("delivered_text") or ""), "undelivered": M(e.get("undelivered_text") or ""),
                          "items": items_at.get(e["id"], []), "gates": gate_at.get(e["id"], [])})
        elif t == "tool_call":
            seq += 1
            turns.append({"k": "tool", "n": seq, "id": e["id"], "name": e.get("tool_name"), "args": MJ(e.get("arguments") or {}),
                          "inserted": ins[k_call] if k_call < len(ins) else False, "items": [], "gates": gate_at.get(e["id"], [])}); k_call += 1
        elif t in ("tool_result", "tool_error"):
            for x in reversed(turns):
                if x["k"] == "tool" and "out" not in x:
                    x["out"] = MJ(e.get("result") if t == "tool_result" else e.get("error")); x["error"] = t == "tool_error"
                    x["result_id"] = e["id"]; x["fault"] = (e.get("annotations") or {}).get("fault") or ((e.get("error") or {}).get("code") if t == "tool_error" else None)
                    x["items"] = x.get("items", []) + items_at.get(e["id"], []); x["gates"] = x.get("gates", []) + gate_at.get(e["id"], []); break
    r = rs[pid]; acc = not r["after"]
    reasons = [] if acc else [f"{g}: {' | '.join(v)}" for g, v in r["after"].items()]
    if not acc and why.get(pid): reasons = [x for x in why[pid] if x not in reasons] + reasons if not r["after"] else reasons
    circ = d["plan"].get("circumstance") or {}
    gl = [{"gate": g, "rule": rule_of(g, x), "reason": M(str(x))} for g, v in (r["after"] or {}).items() for x in v]
    calls.append({"id": pid, "lang": d["plan"]["language"], "dir": d["plan"]["direction"], "arch": d["plan"]["archetype"].replace("AUT-ARCH-", ""),
                  "stratum": d["plan"].get("mode"), "circumstance": M(circ.get("text") or "none (ordinary call)"), "circumstance_id": circ.get("id"),
                  "natural_events": list((d["plan"].get("natural_events") or {}).keys()), "situation_kind": d["plan"].get("situation_kind"),
                  "gates": gl, "dropped_plants": d["plan"].get("dropped_infeasible") or [],
                  "composite": d["trace"].get("composite_id"), "mode": d["plan"]["mode"],
                  "conds": [{"c": c["condition"], "s": c["sub_axis"], "turn": c["caller_turn"]} for c in d["plan"]["conditions"]],
                  "accepted": acc, "was_accepted": not r["before"], "reasons": [M(x) for x in reasons],
                  "repairs": [{"turns": x.get("turns"), "reasons": {k: [M(z) for z in v] for k, v in (x.get("reasons") or {}).items()}} for x in d["side"].get("repairs") or []],
                  "items": r["items"], "turns": turns, "n_items_derived": len(_its),
                  "plants": [{"turn": c_["caller_turn"], "c": c_["condition"], "s": c_["sub_axis"], "name": sub_name(c_["sub_axis"])[0], "locator": c_.get("locator"),
                              "fault": c_.get("fault_type"), "confusion": c_.get("confusion_type")} for c_ in d["plan"].get("conditions") or []],
                  "planted_lines": {str(k_): {"critical": v_.get("critical"), "recognised": v_.get("recognised"), "insert": (v_.get("insert_call") or {}).get("name")}
                                    for k_, v_ in (d["side"].get("planted_lines") or {}).items()},
                  "first_draft_issues": {k_: [M(str(x_))[:200] for x_ in v_] for k_, v_ in (d["side"].get("first_draft_issues") or {}).items()},
                  "storyline": ({"source": (d["side"].get("storyline") or {}).get("source"), "steps": [{"k": x.get("k"), "kind": x.get("kind"), "plant": x.get("plant"),
                                 "on": x.get("on"), "tool": x.get("tool"), "fault": x.get("fault")} for x in (d["side"].get("storyline") or {}).get("steps") or []],
                                 "bound": (d["side"].get("storyline_bind") or {}).get("bound"), "step_turn": (d["side"].get("storyline_bind") or {}).get("step_turn")}
                                if d["side"].get("storyline") else None),
                  "persona": M(((d["plan"].get("persona") or {}).get("name") or "")), "agent": agent_of(d["trace"].get("agent_system_prompt") or "")})
acc = [c for c in calls if c["accepted"]]; items = [s for c in acc for s in c["items"]]
from collections import Counter
cov = Counter(items); allsub = sorted(set(tgt) | set(cov))
summary = {"calls": len(calls), "accepted": len(acc), "spend_inr": round(spend * 100, 2), "inr_per_accepted": round(spend * 100 / max(len(acc), 1), 2),
           "items": len(items), "validated": sum(1 for s in items if tier_of(s) == "validated"),
           "coverage": [{"s": s, "tier": tier_of(s), "n": cov.get(s, 0), "target": tgt.get(s)} for s in allsub]}
json.dump({"summary": summary, "calls": calls}, open(OUT, "w"), ensure_ascii=False)
print(json.dumps({k: v for k, v in summary.items() if k != "coverage"}), os.path.getsize(OUT))
