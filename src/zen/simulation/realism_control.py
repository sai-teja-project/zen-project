"""Reference-agent turn-function realism control (realism-control/1, 2026-11-23). GENERATION-ONLY.

Evidence (hi10-20261122 vs the good-call reference, same classifier, zen.evaluation.turn_function): generated agent turns
median 29 words / 62% end in a question vs 21 / 28%; plain simple answers 1% vs 16%, acknowledgements 0% vs 5%; multi-part
turns 30 words / 69% questions vs 24 / 26%. Cause: every turn bundles an answer with a follow-up question; the deployer
coaching ("hand the floor back (one question, or a pause...)") and the pacing rule conflict and the model resolves toward
asking. The deployer prompt is the frozen candidate interface and is NOT changed.

Control, before reference-agent speech enters the canonical trace:
  1. deterministic triggers (no trigger -> no change, no model call):
       avoidable_question   ends in a question, and the turn is not a clarification or consent request
       over_length          longer than the production p75 for its turn function (no universal cap)
       repetition           most of its content words were already said by the agent earlier in the call
       robotic_register     bookish/formal words the colloquial skill replaces (सुनिश्चित, पुष्टि, सत्यापित, ...)
       premature_close      a closing while the caller's last turn asked something
  2. one bounded, meaning-preserving revision by the reference agent's own model, told the turn's function and the
     production length for it; it may also answer KEEP.
  3. deterministic guards; ANY failure keeps the original: every number/amount/date/identifier preserved and none added;
     every business qualifier kept (indicative, inspection, charge, approval, consent, safety ...); a clarification or
     consent turn still asks; not longer than the original; no new deterministic self-check finding.
Every decision is recorded in the simulation record (never in the canonical trace or candidate input)."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from typing import Any

VERSION = "realism-control/1"
BOOKISH = re.compile(r"(सुनिश्चित|पुष्टि|सत्यापित|सत्यापन|उपलब्धता|कृपया ध्यान|अनुरोध है|निम्नलिखित|उपरोक्त|प्रक्रिया पूर्ण|हेतु|अतिरिक्त लाभ|"
                     r"इसके अतिरिक्त|चूंकि|हालांकि|सहायता प्रदान)")
QUALIFIERS = re.compile(r"(indicative|अनुमानित|inspection|इंस्पेक्शन|charge|चार्ज|शुल्क|fee|फीस|approval|approve|अप्रूव|credit|consent|"
                        r"सहमति|safety|सुरक्षित|safe|guarantee|गारंटी|policy|पॉलिसी|lender|bank|बैंक|GST|tax|टैक्स|refund|रिफंड|"
                        r"deduction|कटौती|terms|शर्त)", re.I)
REVISE = """You polish ONE spoken turn of a dealership phone agent (Hindi, natural code-mixing) BEFORE it is spoken.
The agent has already decided WHAT to say; you only make it sound like a good human agent on a real call.
Turn function: {function}. Real agents' turns of this function: median {median} words, 75% are {p75} words or fewer.
Issues found: {issues}
What the caller just said: «{customer}»
Agent's earlier turns in this call (do not repeat them): {earlier}
The turn: «{turn}»
Rules: keep EVERY number, amount, date, time, name, identifier, condition, qualification (indicative, subject to
inspection, charges, approval, credit, safety), consent request and required explanation exactly; never add facts. Remove
a closing follow-up question only if the caller does not need to answer it for the call to proceed (an offer they did
not ask for, "aur kuch?" fillers, re-asking what is settled); keep any question that asks for missing information,
a decision or consent. Remove repetition of what the agent already said. Plain spoken Hindi; English for common business
words. No length target: say what this moment needs. If the turn is already right, answer KEEP.
Output ONLY JSON: {{"decision": "keep" | "revise", "text": "<the turn as it should be spoken>", "changes": ["..."]}}"""


@lru_cache(maxsize=1)
def reference() -> dict:
    from zen.paths import PROMPTS
    return json.loads((PROMPTS.parent / "registries/linguistic/agent_turn_function_reference_v1.json").read_text())["functions"]


def _content(t: str) -> set[str]:
    return {w.lower() for w in re.findall(r"\w{4,}", t or "")}


def triggers(text: str, function: str, customer_last: str, earlier_agent: list[str]) -> list[str]:
    ref = reference(); fn = ref.get(function) or ref.get("multi_part")
    if function == "tool_result":
        fn = ref["multi_part"]
    out = []
    w = len(text.split())
    if text.rstrip().endswith("?") and function not in ("clarification", "consent"):
        out.append("avoidable_question")
    if w > fn["p75_words"]:
        out.append(f"over_length ({w} words; production p75 {fn['p75_words']} for {function})")
    said = set().union(*[_content(x) for x in earlier_agent]) if earlier_agent else set()
    c = _content(text)
    if said and c and len(c & said) / len(c) >= 0.6 and w > 8:
        out.append("repetition")
    if BOOKISH.search(text):
        out.append("robotic_register")
    if function == "closing" and (customer_last or "").rstrip().endswith("?"):
        out.append("premature_close")
    return out


def _entities(t: str) -> set[str]:
    from zen.validation.validators import entities
    return {re.sub(r"[,\s]", "", x) for x in entities(t or "") if len(re.sub(r"\D", "", x)) >= 1}


def guard(original: str, revised: str, function: str) -> list[str]:
    probs = []
    eo, er = _entities(original), _entities(revised)
    if eo - er:
        probs.append(f"lost values {sorted(eo - er)[:5]}")
    if er - eo:
        probs.append(f"added values {sorted(er - eo)[:5]}")
    qo = {m.group(0).lower() for m in QUALIFIERS.finditer(original)}
    qr = {m.group(0).lower() for m in QUALIFIERS.finditer(revised)}
    if qo - qr:
        probs.append(f"lost qualifiers {sorted(qo - qr)}")
    if function in ("clarification", "consent") and original.rstrip().endswith("?") and not revised.rstrip().endswith("?"):
        probs.append("a clarification/consent turn must still ask")
    if len(revised.split()) > len(original.split()):
        probs.append("longer than the original")
    if not revised.strip():
        probs.append("empty")
    if "<end_call/>" in original and "<end_call/>" not in revised:
        probs.append("end_call tag lost")
    return probs


async def control(text: str, *, function: str, customer_last: str, earlier_agent: list[str], client, ref: str = "",
                  extra_check=None) -> tuple[str, dict[str, Any]]:
    """Return (speech, record). No trigger -> unchanged without a model call."""
    from zen.generation.generator import extract_json
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    rec: dict[str, Any] = {"version": VERSION, "function": function, "triggers": triggers(text, function, customer_last, earlier_agent)}
    if not rec["triggers"]:
        rec["decision"] = "no_trigger"; return text, rec
    fn = reference().get("multi_part" if function == "tool_result" else function) or reference()["multi_part"]
    prompt = REVISE.format(function=function.replace("_", " "), median=fn["median_words"], p75=fn["p75_words"],
                           issues="; ".join(rec["triggers"]), customer=(customer_last or "")[-400:],
                           earlier=" | ".join(x[:160] for x in earlier_agent[-4:]) or "(none)", turn=text)
    r = await client.complete(LLMRequest(system="Output only JSON.", stage="realism_control", max_tokens=2000,
                                         messages=[Message(role="user", content=prompt)], metadata={"ref": ref}))
    try:
        d = extract_json(r.text)
    except ValueError:
        rec["decision"] = "kept (unparseable revision)"; return text, rec
    if d.get("decision") != "revise" or not (d.get("text") or "").strip():
        rec["decision"] = "kept (reviser: keep)"; return text, rec
    new = d["text"].strip().strip('«»"')
    if "<end_call/>" in text and "<end_call/>" not in new:
        new = new + " <end_call/>"
    probs = guard(text, new, function)
    if not probs and extra_check is not None:
        probs += extra_check(new)
    rec.update({"original": text, "proposed": new, "changes": d.get("changes"), "guard": probs})
    if probs:
        rec["decision"] = "kept (guard failed)"; return text, rec
    rec["decision"] = "revised"; rec["words"] = [len(text.split()), len(new.split())]
    return new, rec
