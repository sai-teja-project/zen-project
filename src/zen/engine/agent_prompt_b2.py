"""agent-prompt-b2/1 (owner decision 2026-12-02, amendment 27): the resource-grounded over-asking fix for the GOLD reference agent, selected ONLY by the engine
profile `zen-v3-gold-b2` (key `agent_prompt: b2`); the default profile `zen-v3-gold` is unchanged.
Diagnosis: docs/STATUS_2026-12-02.md 8.3 / 8.7 / 8.8. What it does, in order:
  1. removes the three VOICE_STYLE clauses that conflict with AGENT_NOTES ("hand the floor back (one question...)", "check what they understood", "offer the next step");
  2. appends the existing agent-rules/1 and agent-rules/2 texts (simulation/engine.py AGENT_RULES_TEXT, AGENT_RULES_2; before this change only the Engine W agent applied them);
  3. for hi-IN only, appends a REF-2 same-slice aggregate line (hi/automotive, ranges from the 95% CIs, worded as a tendency, never a target). Tamil gets no numbers (report-only slice).
Unchanged: every SOP confirmation and read-back in the deployer business prompt, all gates, the tightener, the caller prompt and its length bands.
No production text is used: aggregates and existing repo prompt text only (prod_overlap_check: 0 hits)."""
from __future__ import annotations

import json
import re
from pathlib import Path

VERSION = "agent-prompt-b2/1"
REF2 = Path(__file__).resolve().parents[3] / "registries/linguistic/production_aggregates/ref2_reference_v2.json"
CLAUSES = ("then hand the floor back (one question, or a pause for them to react). One question at a time.",
           "; if they sound confused, slow down and check what they understood",
           "; if something is unknown, say so briefly and offer the next step")


def hi_line() -> str:
    r = json.loads(REF2.read_text())["reference"]["hi"]["stats"]
    q = lambda k: r[k]["ci95"]                                           # noqa: E731
    pct = lambda lo_hi: f"{round(lo_hi[0] * 100)}-{round(lo_hi[1] * 100)}%"   # noqa: E731
    return ("\nProduction agents in this language (code-measured on good Hindi automotive calls; a tendency, not a rule): asking permission or consent is about "
            f"{pct(q('q_kind_rate.consent'))} of turns, checking understanding {pct(q('q_kind_rate.check_in'))}, asking for a missing value {pct(q('q_kind_rate.missing_value'))}, "
            f"asking for identity {pct(q('q_kind_rate.identity'))}; about {pct(q('question_ending_rate'))} of turns end in a question, mostly to get a value or a decision.")


def apply(agent_system: str, language: str) -> str:
    """the b2 agent system prompt from the standard GOLD one (deployer_v2(...) + AGENT_NOTES)."""
    from zen.simulation import engine as EN
    t = agent_system
    for c in CLAUSES:
        t = t.replace(c, "")
    return t + EN.AGENT_RULES_TEXT + EN.AGENT_RULES_2 + (hi_line() if (language or "").startswith("hi") else "")


def active() -> bool:
    from zen.simulation.opening import profile
    p = profile()
    return bool(p and p.get("agent_prompt") == "b2")
