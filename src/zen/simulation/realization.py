"""Decision / realization separation (realization/1, 2026-11-22). Generation-side only; candidates never see it.

Q4 finding: when the turn plan was only advice inside the participant prompt, the model ignored it silently (0 of 189
customer turns declared "beyond_plan", median still 14 words vs 7 in real automotive calls). The fundamental change is
structural: the participant that KNOWS everything (private state, goals) decides what to do, and a separate realizer that
knows only the moment says it.

Customer:  decide (private state + heard + skill menu) -> {act, content, draft}  ->  realize (last agent line, chosen
           skill, content, persona speech register, retrieved real lines for that skill) -> spoken words.
           The realizer cannot add facts (it never sees private state); it may only say less. What is not said stays in
           the customer's state and can come out on a later turn.
Agent:     the reference agent decides tools + content as before; the realizer turns the draft into one spoken phone turn
           (answer first, <=2 new facts, <=1 question) and must keep every number, commitment, and required disclosure.
           It never sees tool schemas or business data beyond the draft, so it cannot invent grounding.
Both drafts and realized text are recorded for audit; validators run on the realized (spoken) text."""
from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

from zen.providers.base import LLMRequest
from zen.schemas.checkpoint import Message

VERSION = "realization/1"
REPO = Path(__file__).resolve().parents[3]


class SkillLibrary:
    def __init__(self, path: str | None = None, examples: str | None = None):
        self.lib = json.loads(Path(path or REPO / "registries/behaviour/skill_library_v1.json").read_text())
        ex = Path(examples) if examples else Path.home() / "zen_private_prod/skill_examples_v1.json"
        self.examples = json.loads(ex.read_text())["examples"] if ex.exists() and __import__("os").environ.get("ZEN_EXEMPLARS_AUTHORISED", "") == "1" else {}
        self.by_id = {s["id"]: s for s in self.lib["customer_skills"]}

    def menu(self, agent_act: str) -> list[dict[str, Any]]:
        return sorted([s for s in self.lib["customer_skills"] if s["trigger"]["agent_act"] == agent_act],
                      key=lambda s: -s["p_given_trigger"])

    def retrieve(self, agent_act: str, customer_act: str, k: int = 4, seed: str = "") -> tuple[dict | None, list]:
        s = self.by_id.get(f"C.{agent_act}.{customer_act}")
        if s is None:      # nearest: same customer act under any trigger
            cands = [x for x in self.lib["customer_skills"] if x["customer_act"] == customer_act]
            s = max(cands, key=lambda x: x["pairs"]) if cands else None
        ex = list(self.examples.get(s["id"], [])) if s else []
        random.Random(seed).shuffle(ex)
        return s, ex[:k]


def menu_text(lib: SkillLibrary, agent_act: str) -> str:
    m = lib.menu(agent_act)
    if not m:
        return ""
    rows = "; ".join(f"{s['customer_act']} ({round(100 * s['p_given_trigger'])}%, typically {s['median_words']} words)" for s in m[:6])
    return (f"WHAT REAL CALLERS DO RIGHT AFTER THIS KIND OF AGENT TURN ({agent_act.replace('_', ' ')}), measured on real calls: {rows}. "
            "Pick the ONE act that fits YOUR situation and goals now (any act is allowed if your situation calls for it).")


DECIDE_TAIL = """

DECISION FORMAT FOR THIS TURN: besides the fields above, add
  "act": "<your ONE main act now: answer_slot | affirm | deny | acknowledge | ask_question | give_unsolicited_info |
          object_or_negotiate | conditional_accept | defer_or_hesitate | request_repeat | complain_or_narrate | close>",
  "content": "<the one thing you want to get across now, in a few words (your intent, not the wording)>"
and put a draft in "utterance". A separate step will turn it into how you actually say it on the line."""

REALIZE_CUSTOMER = """You voice an ordinary Indian caller on a phone call, in spoken {language} as people really speak it (code-mixing
and romanised words normal). You do NOT decide anything: the caller has already decided what to do. Say it the way a real
caller would at this moment.

The agent just said: «{agent}»
The caller's decision: act = {act} ({definition}); what to get across = {content}
Their draft (may be too long or too written): «{draft}»
How this caller talks: {style}

Real callers doing this ({act} after a {agent_act}) typically use {median} words; {short}% use 3 words or fewer. Real lines
of this kind (other calls; rhythm only, never copy content):
{examples}

Rules: say only what the act and content need. Never add a fact, number or name that is not in the draft. Leave out anything
in the draft that the agent did not ask for unless the act itself is volunteering it. A longer turn is right only for
complaining/narrating or a strong objection. Output ONLY the spoken words (or [silence])."""

REALIZE_AGENT = """You voice a business's phone agent in spoken {language} (code-mixing normal). The agent has ALREADY decided
what to say; you turn its draft into one natural spoken phone turn, the way a good human agent paces a call.

The caller just said: «{customer}»
Agent draft: «{draft}»

Rules: answer what the caller just said first. Keep every number, price, date, time, name, commitment, condition and
required disclosure that the draft states. Keep at most one question, at the end. Drop restating what the caller said, filler
courtesy and repetition of what was already told. Never add a fact, number or promise not in the draft. If the draft already
reads like a natural phone turn, return it unchanged. If it contains <end_call/>, keep it at the end.
Output ONLY the agent's spoken words."""


async def realize_customer(client, lib: SkillLibrary, *, language: str, agent_line: str, agent_act: str, decision: dict,
                           style: str, ref: str) -> tuple[str, dict]:
    act = (decision.get("act") or "").strip() or "answer_slot"
    draft = decision.get("utterance") or ""
    skill, ex = lib.retrieve(agent_act, act, seed=ref)
    examples = "\n".join(f"- agent: {e['agent'][:160]}\n  caller: {e['customer']}" for e in ex) or "(none)"
    prompt = REALIZE_CUSTOMER.format(language=language, agent=agent_line[-600:], act=act, definition=(skill or {}).get("definition", act),
                                     content=decision.get("content") or draft, draft=draft, style=style or "ordinary",
                                     agent_act=agent_act.replace("_", " "), median=(skill or {}).get("median_words", 5),
                                     short=round(100 * ((skill or {}).get("share_le3_words") or 0.4)), examples=examples)
    r = await client.complete(LLMRequest(system="Output only the spoken words.", stage="customer_realize", max_tokens=2000,
                                         messages=[Message(role="user", content=prompt)], metadata={"ref": ref + "-realize"}))
    text = (r.text or "").strip().strip('"«»')
    if text.startswith("[silence]"):
        text = ""
    return text, {"version": VERSION, "skill": (skill or {}).get("id"), "act": act, "draft": draft, "examples": len(ex),
                  "draft_words": len(draft.split()), "realized_words": len(text.split()), "model": r.model}


async def realize_agent(client, *, language: str, customer_line: str, draft: str, ref: str) -> tuple[str, dict]:
    if len(draft.split()) <= 18:
        return draft, {"version": VERSION, "unchanged": "short draft"}
    r = await client.complete(LLMRequest(system="Output only the spoken words.", stage="agent_realize", max_tokens=2000,
                                         messages=[Message(role="user", content=REALIZE_AGENT.format(language=language, customer=customer_line[-600:], draft=draft))],
                                         metadata={"ref": ref + "-realize"}))
    text = (r.text or "").strip().strip('"«»')
    if not text:
        return draft, {"version": VERSION, "unchanged": "empty realization"}
    import re
    nums = lambda t: set(re.findall(r"\d[\d,.:]*", t))
    if nums(draft) - nums(text):          # never lose a stated number/time/price: fall back to the decided draft
        return draft, {"version": VERSION, "unchanged": "realization dropped a number", "rejected": text}
    if "<end_call/>" in draft and "<end_call/>" not in text:
        text += " <end_call/>"
    return text, {"version": VERSION, "draft": draft, "draft_words": len(draft.split()), "realized_words": len(text.split()), "model": r.model}


# =============================================================================================== realization/2 (2026-11-22)
# Q5 finding: realization/1 halved customer turns (14 -> 8 words) but customer agency fell 58% -> 35%: the realizer, seeing
# only the moment, dropped the customer's own goals and objections as "not asked". Agent turns were unchanged (draft 32 ->
# spoken 31): the excess was decided content, not wording. realization/2:
#  - customer: the DECISION names what must come across now (goal, objection, decision, uncertainty, relevant volunteered
#    information); the realizer must voice every such item and may compress only the rest. Agency is decided with full
#    private state, never by the realizer.
#  - causal comprehension: whether the caller followed the agent's whole turn depends on observable causes (turn length,
#    number of figures, the caller's surroundings from the situation's channel, line noise); a caller who followed only part
#    of a long turn reacts to what they caught. Probabilities are a stated model (not measured), recorded per turn.
#  - reference agent: pacing is decided BEFORE speech by the agent itself (full context, tools, policy): it states what the
#    caller needs now and what can wait; deferred items are carried as its own agenda to later turns. No word or fact caps.
VERSION2 = "realization/2"

DECIDE_TAIL_V2 = """

DECISION FORMAT FOR THIS TURN: besides the fields above, add
  "act": "<your ONE main act now: answer_slot | affirm | deny | acknowledge | ask_question | give_unsolicited_info |
          object_or_negotiate | conditional_accept | defer_or_hesitate | request_repeat | complain_or_narrate | close>",
  "keep": [{"kind": "goal" | "objection" | "decision" | "uncertainty" | "volunteer", "gist": "<a few words>"}],
  "content": "<the one thing you want to get across now, in a few words>"
"keep" lists what YOU need to get across now for your own sake: pursuing your objectives, pushing back, stating a decision
or condition, saying you are unsure, or mentioning something relevant the agent has not asked. It may be empty. It is never
about being polite. Your own goals matter: if the agent's turn leaves an opening and an objective of yours is still open,
pursue it.
Numbers, dates and amounts: say them as you actually remember them (approximate unless you have them written down).
Put a draft in "utterance". A separate step will turn it into how you actually say it on the line."""

REALIZE_CUSTOMER_V2 = REALIZE_CUSTOMER.replace(
    "Rules: say only what the act and content need.",
    "MUST come across (every item, briefly, in your own words): {keep}\nRules: say only what the act, content and the MUST items need.").replace(
    "Leave out anything\nin the draft that the agent did not ask for unless the act itself is volunteering it.",
    "Leave out anything\nelse in the draft that the agent did not ask for.")

BRIEF_ACTS = ("affirm", "deny", "acknowledge", "answer_slot", "request_repeat")
REALIZE_CUSTOMER_V3_TAIL = """
Nothing of your own to add this turn: {brief}. If yes, say it the way people answer on the phone without thinking: a word
or a few. Your last openers on this call were: {recent}. People don't start every reply the same way; vary naturally
(or just start with the content)."""

BUSY = ("children", "kids", "traffic", "driving", "office", "work", "shop", "market", "kitchen", "travel", "bus", "train", "noise", "crowd")


def comprehension(agent_line: str, channel: dict, rng) -> dict:
    """Causal comprehension model (stated, not measured): P(caller follows only part of the agent's turn) rises with turn
    length and figures, and with a distracting environment / noisy line from the situation."""
    import re as _re
    w = len(agent_line.split()); figs = len(_re.findall(r"\d[\d,]*", agent_line))
    bg = str(channel.get("background", "")).lower(); noise = str(channel.get("noise", "")).lower()
    distract = any(b in bg for b in BUSY)
    p = 0.02 + 0.012 * max(0, w - 15) + 0.04 * max(0, figs - 1) + (0.10 if distract else 0) + (0.06 if noise in ("intermittent", "high") else 0)
    p = min(p, 0.7)
    partial = rng.random() < p
    causes = [c for c, on in (("long turn", w > 25), ("several figures", figs > 1), ("distracting surroundings", distract), ("noisy line", noise in ("intermittent", "high"))) if on]
    return {"model": "comprehension/1 (stated)", "p_partial": round(p, 3), "partial": partial, "causes": causes, "agent_words": w}


def comprehension_note(agent_line: str, info: dict) -> str:
    if not info["partial"]:
        return ""
    import re as _re
    sents = [s for s in _re.split(r"(?<=[।?!.])\s+", agent_line.strip()) if s]
    caught = sents[-1] if sents else agent_line[-120:]
    return ("\n\nWHAT YOU ACTUALLY TOOK IN: because of " + ", ".join(info["causes"] or ["the moment"]) +
            f", you did not follow all of the agent's last turn; you mainly caught: «{caught}». React as someone who caught "
            "only that (you may ask about what you missed, or respond to what you caught).")


async def realize_customer_v2(client, lib: SkillLibrary, *, language: str, agent_line: str, agent_act: str, decision: dict,
                              style: str, ref: str, recent: list[str] | None = None) -> tuple[str, dict]:
    act = (decision.get("act") or "").strip() or "answer_slot"
    draft = decision.get("utterance") or ""
    keep = [k for k in (decision.get("keep") or []) if isinstance(k, dict) and k.get("gist")]
    skill, ex = lib.retrieve(agent_act, act, seed=ref)
    examples = "\n".join(f"- agent: {e['agent'][:160]}\n  caller: {e['customer']}" for e in ex) or "(none)"
    prompt = REALIZE_CUSTOMER_V2.format(language=language, agent=agent_line[-600:], act=act, definition=(skill or {}).get("definition", act),
                                        content=decision.get("content") or draft, draft=draft, style=style or "ordinary",
                                        agent_act=agent_act.replace("_", " "), median=(skill or {}).get("median_words", 5),
                                        short=round(100 * ((skill or {}).get("share_le3_words") or 0.4)), examples=examples,
                                        keep="; ".join(f"{k.get('kind')}: {k['gist']}" for k in keep) or "(nothing beyond the act)")
    if recent is not None:          # realization/3: causal brevity (act + nothing to keep) and own-opener variation
        prompt += REALIZE_CUSTOMER_V3_TAIL.format(recent=", ".join(recent) or "(none yet)",
                                                  brief="yes" if (act in BRIEF_ACTS and not keep) else "no")
    r = await client.complete(LLMRequest(system="Output only the spoken words.", stage="customer_realize", max_tokens=2000,
                                         messages=[Message(role="user", content=prompt)], metadata={"ref": ref + "-realize"}))
    text = (r.text or "").strip().strip('"«»')
    if text.startswith("[silence]"):
        text = ""
    return text, {"version": VERSION2, "skill": (skill or {}).get("id"), "act": act, "keep": keep, "draft": draft, "examples": len(ex),
                  "draft_words": len(draft.split()), "realized_words": len(text.split()), "model": r.model}


AGENT_PACING = """

PACING (decide before you speak; this is how good human agents run a phone call): first decide what the caller needs from
you NOW to follow, answer or decide, given what they just said; everything else waits for the moment it becomes relevant.
Never hold back anything the caller asked for, anything needed for accuracy or for the decision in front of them, or any
required disclosure, condition or consent; explain fully when the caller needs an explanation.
Before your spoken words, write one line: <pace>now: <what you will cover now>; later: <items you will bring up when
relevant, or none></pace>. Then the words you say aloud. The <pace> line is never spoken."""


AGENT_PACING_V3 = """

DECIDING YOUR TURN (realization/3; how good human agents run a phone call): first decide what the caller needs from you NOW
to follow, answer or decide, given what they just said; everything else waits for the moment it becomes relevant.
Never hold back anything the caller asked for, anything needed for accuracy or for the decision in front of them, or any
required disclosure, condition or consent; explain fully when the caller needs an explanation.
Sequencing: respond to what the caller just said, then at most one next step. One decision or question at a time; the
caller replies where your turn naturally ends.
Do not repeat back what the caller just told you, and do not repeat what you already told them, unless they ask or
misheard. Confirm a value only when it matters: right before you act on it with a system change (if not already
confirmed), or when the caller's answer was unclear. Never re-ask or re-confirm anything already settled.
Before your spoken words, write one line: <pace>now: <what you will cover now>; later: <items to bring up when relevant,
or none>; settled: <facts the caller has now confirmed or agreed, or none></pace>. Then the words you say aloud. The <pace>
line is never spoken."""


# realization/4 (2026-11-22). Evidence (good-call reference, 3,446 agent turns, aggregates only) vs fresh-hi-r3 (81 turns):
# turns ending in a question 28% vs 77%; numbers per turn 0.24 vs 1.57; sentences per turn 3.5 vs 3 but about twice the
# words per sentence (conditions and disclaimers bundled into the first mention of every figure). The pacing decision
# itself was already lean (median 2 items). So the change is to three DECISIONS, not to wording or length:
# when to hand the turn back, when a condition is due, and which alternative to lead with.
AGENT_PACING_V4 = AGENT_PACING_V3.replace(
    "Sequencing: respond to what the caller just said, then at most one next step. One decision or question at a time; the\n"
    "caller replies where your turn naturally ends.",
    "Sequencing: respond to what the caller just said. Then decide whether the turn should simply end there: after an answer\n"
    "the caller usually reacts on their own, so ask a question or propose a next step only when you need something from\n"
    "them to proceed, or a decision is actually due now. One decision or question at a time.\n"
    "Conditions and caveats (indicative, subject to inspection, fees, eligibility) come when they bear on what the caller is\n"
    "deciding, and always before they commit to anything; not attached to every mention of a figure. Where a business policy\n"
    "says when something must be stated, follow the policy.\n"
    "When there are several options, give the one the caller asked about or is most likely to want, and mention briefly that\n"
    "others exist; the full comparison only if they want it.\n"
    "Commit only to what your records or a completed action support: say what you will do or what the system shows, not an\n"
    "outcome nobody has confirmed (a time, an approval, a refund, a price). What the caller has not said about themselves,\n"
    "you do not state as their fact or intention.")
AGENT_PACING_V4 = AGENT_PACING_V4.replace("settled: <facts the caller has now confirmed or agreed, or none>",
                                          "settled: <facts the caller has confirmed or agreed, and constraints they stated (times, budget, "
                                          "who decides), or none>")
assert AGENT_PACING_V4 != AGENT_PACING_V3 and "constraints they stated" in AGENT_PACING_V4


def split_pace(text: str) -> tuple[str, dict | None]:
    import re as _re
    m = _re.search(r"<pace>(.*?)</pace>", text or "", _re.S)
    if not m:
        return text, None
    spoken = (text[:m.start()] + text[m.end():]).strip()
    body = m.group(1)
    settled = _re.search(r"settled:\s*(.*)$", body, _re.S)
    settled_items = [x.strip() for x in _re.split(r"[;,]\s*", settled.group(1)) if x.strip() and x.strip().lower() not in ("none", "nothing", "-")] if settled else []
    if settled:
        body = body[:settled.start()].rstrip("; ")
    later = _re.search(r"later:\s*(.*)$", body, _re.S)
    later_items = [x.strip() for x in _re.split(r"[;,]\s*", later.group(1)) if x.strip() and x.strip().lower() not in ("none", "nothing", "-")] if later else []
    now = _re.search(r"now:\s*(.*?)(;\s*later:|$)", body, _re.S)
    out = {"version": VERSION2, "now": (now.group(1).strip() if now else body.strip()), "later": later_items}
    if settled:
        out["settled"] = settled_items
    return spoken, out


def opening_skill_text(sit, direction: str) -> str:
    """Generation-only rendering of skill A.outbound_opening (skill-library/1.1) for the REFERENCE agent. Never part of
    the Deployer/Zen prompt; candidates see only the business's own policies."""
    rp = getattr(sit, "recipient", None) or {}
    if direction != "outbound" or rp.get("identity_established") or rp.get("disclosure") == "immediate":
        return ""
    lib = json.loads((REPO / "registries/behaviour/skill_library_v1.json").read_text())
    sk = (lib.get("agent_skills") or {}).get("A.outbound_opening")
    if not sk:
        return ""
    ev = sk["evidence"]
    return ("\n\nOPENING THIS OUTBOUND CALL (how good agents open real calls; in good production calls the first agent turn "
            f"is about {int(ev['first_turn_median_words'])} words and almost never carries figures, and callers answer the "
            f"identity question in about {ev['customer_reply_words_after_identity_question']} words): " + "; ".join(sk["behaviours"]) +
            ". Do this naturally in your own words, in as few turns as the situation allows.")
