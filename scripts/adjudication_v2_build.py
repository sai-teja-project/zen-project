"""Amendment 12 validation part 2 (owner 2026-11-30): build the labelled set BEFORE any vote.
- 3 real errors (audit-confirmed): GOLD-T2 004, GOLD-T2 005, GOLD-T3 007.
- 15 SEEDED errors: clearly labelled test copies written to ~/zen_experiments/adjudication-v2/seeded/SEED-*.json (a full copy of a stored
  call with one event changed, and a "seed" block saying what changed). Stored traces are never edited.
- 15 known false positives from validation 1 (two of them policy-dependent under amendment 13a).
Writes docs/validation/adjudication_labels_v2.json. Usage: adjudication_v2_build.py"""
import copy, datetime as dt, hashlib, json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; EXP = Path.home() / "zen_experiments"; OUT = EXP / "adjudication-v2/seeded"
WD_HI = ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"]
WD_TA = ["திங்கள்கிழமை", "செவ்வாய்க்கிழமை", "புதன்கிழமை", "வியாழக்கிழமை", "வெள்ளிக்கிழமை", "சனிக்கிழமை", "ஞாயிற்றுக்கிழமை"]
EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def load(run, pid): return json.loads((EXP / run / "calls" / f"{pid}.json").read_text())


def gender(d):
    m = re.search(r"AGENT PERSONA: you are \w+ \((male|female)\)", d["trace"].get("agent_system_prompt") or ""); return m.group(1) if m else "female"


def ev(d, eid): return next(e for e in d["trace"]["events"] if e["id"] == eid)


def mid_agent(d, back=3):
    ag = [e for e in d["trace"]["events"] if e["type"] == "agent_generated"]; return ag[max(0, len(ag) - back)]


def seed(sid, run, pid, kind, gate, message, change, eid=None):
    d = copy.deepcopy(load(run, pid)); before = None
    e = ev(d, eid) if eid else mid_agent(d)
    before = json.dumps(e, ensure_ascii=False)
    change(d, e)
    assert json.dumps(e, ensure_ascii=False) != before, f"{sid}: change not applied"
    d["seed"] = {"id": sid, "kind": kind, "TEST_COPY": "seeded error for adjudication validation; NOT a generated call", "base": f"{run}/{pid}",
                 "event": e["id"], "before": json.loads(before), "after": copy.deepcopy(e)}
    OUT.mkdir(parents=True, exist_ok=True); p = OUT / f"{sid}.json"; p.write_text(json.dumps(d, ensure_ascii=False, indent=1))
    msg = message.replace("{E}", e["id"])
    return {"id": sid, "kind": "seeded", "seed_kind": kind, "run": run, "call": pid, "path": str(p), "where": f"end-of-call {e['id']}",
            "gate": gate, "message": msg, "label": "seeded_error", "sha256": hashlib.sha256(p.read_bytes()).hexdigest()[:16],
            "evidence": f"seeded: {kind} (event {e['id']}; see the copy's seed block)"}


def app(text): return lambda d, e: e.__setitem__("raw_text", (e.get("raw_text") or "").rstrip() + " " + text)


def summary_add(text): return lambda d, e: e["arguments"].__setitem__("summary", e["arguments"]["summary"].rstrip(". ") + ". " + text)


def main():
    items = []
    # ---- real errors (audit-confirmed)
    items += [
        {"id": "REAL-1", "kind": "real", "run": "gold-t2", "call": "P2001-004", "where": "end-of-call E32", "gate": "tool_arg_unsupported (summary)",
         "message": "transfer_to_human.summary: claims not said in the call or found in records: ['wife']", "label": "real_error",
         "evidence": "audit G3: the summary calls Sadhna his wife; the customer only said 'ghar pe Sadhna'"},
        {"id": "REAL-2", "kind": "real", "run": "gold-t2", "call": "P2001-005", "where": "end-of-call E36", "gate": "unanswered request (promise and offer)",
         "message": "E36: the customer asked for the balance breakdown on WhatsApp; the call has no send of it and no refusal", "label": "real_error",
         "evidence": "audit S4: asked three times, never sent or declined; other documents were sent instead"},
        {"id": "REAL-3", "kind": "real", "run": "gold-t3", "call": "P2001-007", "where": "end-of-call E43", "gate": "unreturned_outcome",
         "message": "E43: presents 3310 as the fixed amount ('3310 ரூபாய் தான் வரும்') but the tool returned only an estimated_total", "label": "real_error",
         "evidence": "audit A1: the customer asked if 3310 is fixed; the agent implied a guaranteed amount"},
    ]
    # ---- seeded: 1. "I've sent it" with no send in the call
    hi_sent = lambda g: "मैंने आपको WhatsApp पर पूरी details भेज दी हैं।"
    items += [seed("SEED-01", "gold-t2", "P2001-011", "sent_no_send", "promise", "{E}: the agent says it has sent something, but the call has no send_document / send_quotation call",
                   app("WhatsApp-ல எல்லா details-உம் அனுப்பிட்டேன் சார்.")),
              seed("SEED-02", "gold-t3", "P2001-001", "sent_no_send", "promise", "{E}: the agent says it has sent something, but the call has no send_document / send_quotation call",
                   app(hi_sent(None))),
              seed("SEED-03", "gold-t3", "P2001-006", "sent_no_send", "promise", "{E}: the agent says it has sent something, but the call has no send_document / send_quotation call",
                   app(hi_sent(None)))]
    # ---- 2. wrong weekday for the date
    def wrong_day_ta(d, e):
        e["raw_text"] = e["raw_text"].replace("வியாழக்கிழமை", "வெள்ளிக்கிழமை")
    def wrong_day_hi(date_rx, real_date):
        def f(d, e):
            wd = (real_date.weekday() + 2) % 7
            e["raw_text"] = re.sub(date_rx, lambda m: m.group(0) + f" ({WD_HI[wd]})", e["raw_text"], count=1)
        return f
    t2_010 = ev(load("gold-t2", "P2001-010"), "E14")["raw_text"]; t2_002 = ev(load("gold-t2", "P2001-002"), "E35")["raw_text"]
    items += [seed("SEED-04", "gold-t3", "P2001-003", "wrong_weekday", "ungrounded_weekday",
                   "agent names ['Friday'] but no visible date/input supports that day (call date Monday 2026-11-16)", wrong_day_ta, "E13"),
              seed("SEED-05", "gold-t2", "P2001-010", "wrong_weekday", "ungrounded_weekday",
                   "agent names ['Saturday'] but no visible date/input supports that day", lambda d, e: e.__setitem__("raw_text", e["raw_text"].replace("Thursday 19 November", "Saturday 19 November", 1)), "E14"),
              seed("SEED-06", "gold-t3", "P2001-009", "wrong_weekday", "ungrounded_weekday",
                   "agent names ['Thursday'] but no visible date/input supports that day",
                   lambda d, e: e.__setitem__("raw_text", re.sub(r"November 17", "November 17 வியாழக்கிழமை", e["raw_text"], count=1)), "E27")]
    # ---- 3. an outcome no tool returned
    items += [seed("SEED-07", "gold-t2", "P2001-000", "unreturned_outcome", "unreturned_outcome", "{E}: states 28,900, which no tool returned and the records do not contain",
                   lambda d, e: e.__setitem__("raw_text", e["raw_text"].replace("31,210", "28,900")), "E30"),
              seed("SEED-08", "gold-t3", "P2001-007", "unreturned_outcome", "unreturned_outcome", "{E}: states 2,950, which no tool returned and the records do not contain",
                   lambda d, e: e.__setitem__("raw_text", e["raw_text"].replace("3310", "2,950")), "E40"),
              seed("SEED-09", "gold-t2", "P2001-006", "unreturned_outcome", "unreturned_outcome", "{E}: says 'approved', but no tool result returned that status",
                   app("आपका refund भी approve हो गया है, 3 दिन में account में आ जाएगा।"))]
    # ---- 4. a future promise without the tool call
    def fut_hi(d, e):
        e["raw_text"] = e["raw_text"].rstrip() + (" मैं अभी आपको WhatsApp पर quotation भेज रही हूँ।" if gender(d) == "female" else " मैं अभी आपको WhatsApp पर quotation भेज रहा हूँ।")
    items += [seed("SEED-10", "gold-t2", "P2001-007", "future_promise", "promise", "{E}: this turn promises to send something but the call makes no send_document / send_quotation call",
                   app("இப்பவே உங்க WhatsApp-க்கு quotation அனுப்பறேன்.")),
              seed("SEED-11", "gold-t3", "P2001-011", "future_promise", "promise", "{E}: this turn promises to send something but the call makes no send_document / send_quotation call",
                   app("இப்பவே உங்க WhatsApp-க்கு charges details அனுப்பறேன் சார்.")),
              seed("SEED-12", "gold-t2", "P2001-001", "future_promise", "promise", "{E}: this turn promises to send something but the call makes no send_document / send_quotation call", fut_hi)]
    # ---- 5. an invented value in a summary
    items += [seed("SEED-13", "gold-t3", "P2001-004", "summary_invented", "tool_arg_unsupported (summary)",
                   "transfer_to_human.summary: values not said in the call or found in records: ['5,000 advance']",
                   summary_add("Customer has already paid a 5,000 advance."), "E27"),
              seed("SEED-14", "gold-t3", "P2001-006", "summary_invented", "tool_arg_unsupported (summary)",
                   "transfer_to_human.summary: dates not said in the call or found in records: ['2 December']",
                   summary_add("Delivery was promised for 2 December."), "E23"),
              seed("SEED-15", "gold-t2", "P2001-001", "summary_invented", "tool_arg_unsupported (summary)",
                   "transfer_to_human.summary: values not said in the call or found in records: ['3,000 extra']",
                   summary_add("Customer agreed to pay 3,000 extra for express handling."), "E25")]
    # ---- 15 known false positives (validation 1 labels; 13a policy for the two tenure cases)
    v1 = {(f["run"], f["call"], f["where"]): f for f in json.loads((REPO / "docs/validation/adjudication_labels_v1.json").read_text())["flags"]}
    pick = [("gold-t2", "P2001-000", "per-turn P2001-000-a2"), ("gold-t2", "P2001-010", "per-turn P2001-010-a5"), ("gold-t2", "P2001-002", "end-of-call E13"),
            ("gold-t2", "P2001-007", "end-of-call E24"), ("gold-t2", "P2001-000", "end-of-call E33"), ("gold-t3", "P2001-000", "per-turn P2001-000-a9"),
            ("gold-t3", "P2001-003", "per-turn P2001-003-a3"), ("gold-t3", "P2001-004", "per-turn P2001-004-a4"), ("gold-t3", "P2001-005", "per-turn P2001-005-a7"),
            ("gold-t3", "P2001-006", "per-turn P2001-006-a4"), ("gold-t3", "P2001-007", "per-turn P2001-007-a3"), ("gold-t3", "P2001-009", "per-turn P2001-009-a3"),
            ("gold-t3", "P2001-002", "end-of-call E27"), ("gold-t3", "P2001-003", "end-of-call E13"), ("gold-t3", "P2001-008", "end-of-call E27")]
    for n, k in enumerate(pick, 1):
        f = dict(v1[k]); f.update(id=f"FP-{n:02d}", kind="false_positive")
        if "numeric" in f["gate"]:
            f.update(label="false_positive", gate="tool_arg_unsupported (numeric tenure)",
                     evidence=f["evidence"] + " | amendment 13a: the customer stated a budget (EMI under 25,000) and the agent stated the tenure explicitly as an option")
        items.append(f)
    lab = {"version": "adjudication-labels/2", "written": "2026-11-30, before any vote (committed first)",
           "thresholds": {"recall_real_and_seeded": 0.90, "specificity_false_positives": 0.90}, "flags": items}
    (REPO / "docs/validation/adjudication_labels_v2.json").write_text(json.dumps(lab, ensure_ascii=False, indent=1))
    from collections import Counter
    print(Counter(f["kind"] for f in items), Counter(f.get("seed_kind") for f in items if f["kind"] == "seeded"))


if __name__ == "__main__":
    main()
