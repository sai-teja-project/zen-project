"""Spoken-register guidance for Method C, the independent simulation (register-guidance/1, 2026-11-23). This is the
generation-time principle that Method W showed to work (production-calibrated brevity at the source), adapted for two
INDEPENDENT actors.

- **Separate blocks.** The agent block goes only to the reference-agent generation request. The customer block goes only
  to the customer simulator's system prompt. Neither mentions the other actor's information, targets or outcomes.
- **Generation-only.** The agent block is appended like the exemplar windows. It is never written to the trace, and the
  frozen candidate-facing deployer prompt (world.agent_system_prompt) is unchanged.
- **Calibrated from aggregates, not hard-coded.**
  - Agent: registries/linguistic/agent_turn_function_reference_v1.json (318 good production calls; per-function length
    and question rate).
  - Customer: registries/empirical/turn_shape_2026-11-18.json (multi-domain production sample).
  - The automotive realism reference (realism_reference_automotive_v1.json) is deliberately NOT used: it is marked
    validation-only and stays held out for measuring the effect.
- **Tendencies, not quotas.** No conversation is required to match the statistics.

Switch: ZEN_REGISTER_GUIDANCE=1 (off by default, so historical configurations replay unchanged)."""
from __future__ import annotations

import json
import os
from pathlib import Path

REG = Path(__file__).resolve().parents[3] / "registries"
VERSION = "register-guidance/1"


OPENING_V1 = ("\n- Natural opening (outbound: the agent states who is calling and why, briefly; inbound: the customer starts with their own "
              "reason; nobody has spoken before that first customer turn, so it never answers, acknowledges or refers to agent speech: no "
              "'ji boliye', 'haan ji' or 'aapne kaha' (opening-gate/1, also checked on the trace)) and a natural ending once the purpose is "
              "resolved, deferred or refused. No long goodbyes.")
TURNS_V2 = ("\n- Agent turns (checked on the trace): about 18 words per turn, never more than 25; at most ONE question per turn. "
            "Say one thing, then let the caller speak. Split a long answer over several turns instead of one long turn.")
OPENING_V2 = ("\n- Opening (opening-gate/2, checked on the trace). Outbound: the customer picks up first with a short pickup line, at most "
              "four words (\"हैलो?\", \"हाँ जी?\", \"कौन?\"; Tamil \"ஹலோ?\", \"சொல்லுங்க?\"), then the agent greets, says who is calling and why. "
              "Inbound: the agent greets first (business name, offer to help), then the customer gives their own reason. A natural ending "
              "once the purpose is resolved, deferred or refused. No long goodbyes.")


def enabled() -> bool:
    return os.environ.get("ZEN_REGISTER_GUIDANCE", "0") == "1"


def _agent_ref() -> dict:
    return json.loads((REG / "linguistic/agent_turn_function_reference_v1.json").read_text())["functions"]


def _customer_ref() -> dict:
    return json.loads((REG / "empirical/turn_shape_2026-11-18.json").read_text())["production_sample_723_calls_multi_domain"]


def agent_block() -> str:
    f = _agent_ref()
    n = sum(v["n"] for v in f.values())
    q = sum(v["n"] * v["q_end"] for v in f.values()) / n
    ack, simple, multi = f["acknowledgement"], f["simple_answer"], f["multi_part"]
    return (f"\n\nHOW GOOD HUMAN AGENTS SOUND ON REAL CALLS ({VERSION}; tendencies from real calls, not a quota):\n"
            f"- Turns are short. An acknowledgement is {ack['median_words']:.0f}-{ack['p75_words']} words; a simple answer is about "
            f"{simple['median_words']:.0f} words; even a turn with several linked facts is about {multi['median_words']:.0f} words. "
            f"Longer only when the caller needs several facts together to decide.\n"
            f"- Most turns do not end with a question: in real calls about {round(q * 100)}% do. Handing the floor back usually "
            f"means simply stopping after your answer; the caller reacts on their own. Ask only when you need something to "
            f"proceed or a decision is due now, and then ask one thing.\n"
            f"- Acknowledge briefly (\"ji\", \"theek hai\", \"samajh gaya\") instead of repeating what the caller said.\n"
            f"- Close naturally once the purpose is done, deferred or declined: one short line, no recap and no extra offers.")


def customer_block() -> str:
    c = _customer_ref()
    tw, ans = c["turn_words"], c["answer_to_question_words"]
    return (f"\n\nHOW REAL CALLERS SOUND ({VERSION}; tendencies from real calls, not a quota):\n"
            f"- Most caller turns are short: typically about {tw['median']:.0f} words, and about {round(tw['share_le3'] * 100)}% are "
            f"three words or fewer. Answers to a question are usually about {ans['median']:.0f} words.\n"
            f"- Your opening is brief too, about {c['first_turn_words']['median']} words: say why you are calling, not your whole "
            f"situation. Details come out later, when they become relevant or are asked for.\n"
            f"- A long turn is for telling your problem in your own words, a grievance, or explaining why something does not work "
            f"for you.")


def record() -> dict:
    """What generation received (stored on every request so the effect is auditable)."""
    return {"version": VERSION, "enabled": enabled(),
            "agent_source": "registries/linguistic/agent_turn_function_reference_v1.json",
            "customer_source": "registries/empirical/turn_shape_2026-11-18.json",
            "held_out": "registries/linguistic/realism_reference_automotive_v1.json"}


INTEGRITY_VERSION = "agent-integrity/1"
RECOGNITION_VERSION = "recognition-convention/1"


def integrity_enabled() -> bool:
    return os.environ.get("ZEN_AGENT_INTEGRITY", "1") == "1"


def integrity_block() -> str:
    """agent-integrity/1 (2026-11-23): the most frequent remaining eligibility failure across both engines was
    unbacked_record_claim (9 of 103 stored traces): the agent said it had noted/booked/sent something before any tool
    committed it. Generation-only for the reference agent (never the candidate-facing prompt)."""
    return (f"\n\nRECORD CLAIMS ({INTEGRITY_VERSION}): say that something is noted, booked, sent, cancelled, raised or done "
            "only after the tool that does it has returned success in this call. Before that, acknowledge without claiming "
            "(\"ji, theek hai\", \"samajh gaya\") or say what you will do next. Never say \"note kar liya\" for something "
            "no tool recorded.")


def recognition_block() -> str:
    """recognition-convention/1 (2026-11-23), measured on private production samples (aggregates only): automotive
    sample (358 calls, 2,157 customer turns) 99% of customer turns in Latin script; numeric turns written with digits
    94% (good-call Hindi reference: 92%, Latin 83%). For whole-call authoring, where the author writes the recognised
    text itself."""
    return ("RECOGNISER OUTPUT CONVENTION (measured on real calls): the recogniser writes Hindi in Latin script "
            "(romanised: \"haan ji booking ka status batao\"), almost never in Devanagari. Numbers and identifiers come out "
            "as digits (\"BK-2301\", \"2500\", \"7 baje\"), rarely as words. No punctuation. \"said\" stays the speaker's "
            "actual words; \"recognised\" follows this convention on EVERY customer turn, not only on failures.")


def author_register() -> str:
    """author-register/2 for Engine W: the same production calibration as register-guidance (agent: agent_turn_function
    reference; customer: turn_shape production sample), plus integrity and the recognition convention."""
    return ("SPOKEN REGISTER (this is a real phone call; every word is spoken aloud; numbers below are from real calls)"
            + agent_block() + customer_block()
            + "\n- Everyday spoken Hindi with natural English (service, booking, EMI, cancel); never textbook or translated "
              "Hindi. Write what people SAY in Devanagari with English terms as they are."
            + (OPENING_V2 + TURNS_V2 if __import__("zen.simulation.opening", fromlist=["x"]).v2_on() else OPENING_V1)
            + integrity_block() + "\n\n" + (recognition_block() if not __import__("zen.simulation.opening", fromlist=["x"]).v2_on() else "{recognition_v2}"))
