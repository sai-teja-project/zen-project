"""Offline diagnosis of the reference agent's over-asking (no model calls; counts only, no conversation text printed or stored).
Per agent turn: does it end in a question, which kind (question-mix/1), and for consent-kind turns WHY it was asked, from the call's own events:
  required  : a policy-guarded mutating tool call (cancel/reschedule/book/...) follows within the next agent turn (read-back or confirmation before action)
  send_offer: a send_* tool call follows (the agent asked before sending)
  unprompted_offer: an offer / send / callback question although the caller's previous turn did not ask for it (ref2 definition)
  other     : consent asked with no guarded action after it
Back-to-back consent turns are split: with a tool call between them (progress) or without (a repeated ask).
Usage: diagnose_agent_overasking.py <label>=<run_dir> ...  (run_dir holds calls/*.json)"""
import json, re, sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
MUTATING = re.compile(r"^(cancel|reschedule|book|schedule|create|update|approve|escalate|close|register|raise|apply)", re.I)


def analyse(run: Path) -> dict:
    from zen.evaluation.question_mix import kind
    from zen.evaluation.ref2_metrics import OFFER, OFFER_ASK
    from zen.engine.v2_gates import PROMISE, SEND_VERB
    from zen.evaluation.question_mix import ending_clause
    c = Counter(); calls = 0
    for f in sorted((run / "calls").glob("*.json")):
        d = json.loads(f.read_text()); ev = d["trace"].get("events") or []; calls += 1
        ag = [i for i, e in enumerate(ev) if e["type"] == "agent_generated" and (e.get("raw_text") or e.get("text") or "").strip()]
        prev_kind = None; prev_idx = None; last_caller = ""
        for n, i in enumerate(ag):
            for e in ev[(ag[n - 1] if n else 0):i]:
                if e["type"] == "stt_final": last_caller = e.get("text") or ""
            t = (ev[i].get("raw_text") or ev[i].get("text") or "").replace("<end_call/>", "").strip()
            c["agent_turns"] += 1; k = kind(t)
            nxt = ev[i + 1:(ag[n + 1] if n + 1 < len(ag) else len(ev))]
            tools = [e.get("tool_name") or "" for e in nxt if e["type"] == "tool_call"]
            if k: c["question_ending"] += 1; c[f"kind.{k}"] += 1
            if k == "consent":
                q = ending_clause(t) or ""
                offer = bool((PROMISE["send"].search(q) and SEND_VERB.search(q)) or PROMISE["callback"].search(q) or OFFER.search(q))
                if any(MUTATING.match(x) for x in tools): c["consent.required_before_guarded_action"] += 1
                elif any(x.startswith("send_") for x in tools): c["consent.send_offer_then_sent"] += 1
                elif offer and not OFFER_ASK.search(last_caller): c["consent.unprompted_offer_no_action"] += 1
                else: c["consent.other_no_action"] += 1
                if offer and not OFFER_ASK.search(last_caller): c["unprompted_offers_total"] += 1
                if prev_kind == "consent":
                    between = [e for e in ev[prev_idx + 1:i] if e["type"] == "tool_call"]
                    c["consent_b2b_with_tool_between" if between else "consent_b2b_repeated_ask"] += 1
            prev_kind, prev_idx = k, i
    c["calls"] = calls
    return dict(c)


if __name__ == "__main__":
    out = {}
    for a in sys.argv[1:]:
        label, _, p = a.partition("="); out[label] = analyse(Path(p).expanduser())
    print(json.dumps(out, indent=1))
