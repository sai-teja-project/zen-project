"""Agent skill A.outbound_opening (skill-library/1.1, 2026-11-22): conditional outbound-call opening and disclosure
sequencing. Evidence from the GOOD-call reference (quality gate + blind grade; private calls, aggregates only). Lexical
measures across languages (approximate; not human-labelled). The skill is GENERATION-ONLY guidance for the reference agent;
benchmark candidates never see it (their prompt carries only the business's own policies).
Usage: python scripts/build_opening_skill.py"""
import json, re, statistics as st
from pathlib import Path

from zen.validation.recipient import DENY, IDQ

REPO = Path(__file__).resolve().parents[1]
G = Path.home() / "zen_private_prod/good_calls/good_calls.jsonl"
calls = [json.loads(l) for l in G.read_text().splitlines() if l.strip()]
NUM = re.compile(r"\d")
READY = re.compile(r"(abhi baat|अभी बात|time hai|टाइम है|समय है|do minute|दो मिनट|2 minute|free hain|फ्री|convenient|सही समय|ठीक समय)", re.I)


def first_agent(c):
    a = [x for r, x in c["turns"] if r == "agent"]
    return a[0] if a else ""


n = len(calls)
fa = [first_agent(c) for c in calls]
idq = [bool(IDQ.search(x)) and "?" in x for x in fa]
reply_after_id = []
deny_after_id = 0
for c, q in zip(calls, idq):
    if not q:
        continue
    t = c["turns"]; i = next(k for k, (r, _) in enumerate(t) if r == "agent")
    nxt = next((x for r, x in t[i + 1:] if r == "customer"), None)
    if nxt is not None:
        reply_after_id.append(len(nxt.split())); deny_after_id += bool(DENY.search(nxt))
ev = {"calls": n, "agents": len({c["agent_id"] for c in calls}),
      "first_turn_identity_question": round(sum(idq) / n, 3),
      "first_turn_contains_digits": round(sum(bool(NUM.search(x)) for x in fa) / n, 3),
      "first_turn_median_words": st.median(len(x.split()) for x in fa),
      "customer_reply_words_after_identity_question": st.median(reply_after_id) if reply_after_id else None,
      "identity_question_answered_by_someone_else": round(deny_after_id / max(1, len(reply_after_id)), 3),
      "readiness_check_in_first_two_agent_turns": round(sum(any(READY.search(x) for x in [y for r, y in c["turns"] if r == "agent"][:2]) for c in calls) / n, 3)}
skill = {"id": "A.outbound_opening", "role": "agent", "version": "1.1",
         "definition": "Open an outbound call so that the right person is on the line before any account detail is shared, and the purpose comes quickly and naturally.",
         "trigger": {"direction": "outbound", "unless": ["recipient.identity_established", "recipient.disclosure == immediate"]},
         "behaviours": ["greet and say who is calling from which business",
                        "establish the intended person with one natural question by name (identity confirmation, not formal authentication)",
                        "share vehicle, job, price or account details only after the person confirms; business name and general reason may come first",
                        "give the purpose in a few words right after confirmation",
                        "when the matter needs attention (a decision, amounts) and the person sounds busy, check it is a good moment",
                        "if someone else answers: no details, no actions; ask when the customer is reachable or offer a callback",
                        "never re-ask identity once confirmed; no scripted multi-step checks"],
         "not_this_skill": ["formal authentication (OTP, registered-number checks) is business policy for specific actions, not opening etiquette"],
         "evidence": {"source": "good-call reference (realism-reference/good-calls-1), all languages, lexical measures", **ev},
         "limitations": ["lexical identity/readiness cues (approximate, multilingual lists not native-reviewed)",
                         "production direction (inbound/outbound) is not labelled; measures cover all good calls",
                         "AI agents in production, not human agents"]}
p = REPO / "registries/behaviour/skill_library_v1.json"
lib = json.loads(p.read_text())
lib["version"] = "skill-library/1.1"
lib.setdefault("agent_skills", {})["A.outbound_opening"] = skill
p.write_text(json.dumps(lib, indent=1, ensure_ascii=False))
print(json.dumps(ev, indent=1))
