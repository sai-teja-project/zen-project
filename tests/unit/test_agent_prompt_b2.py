"""Amendment 27: profile zen-v3-gold-b2 (agent-prompt-b2/1). The two arms of the paid equivalence test differ ONLY in the agent system prompt."""
import re

import pytest

from zen.engine import agent_prompt_b2 as B2

SOP = ("## Workflow\n2. State the cancellation deduction before cancelling\n3. Cancel only after explicit confirmation of the refund amount\n"
       "- Before cancel_booking, read back the details and get the caller's explicit confirmation.\n"
       "- If a value you heard may be misrecognised, confirm it (read it back) before acting on it.\n")


@pytest.fixture
def assembled():
    from zen.engine.v3 import AGENT_NOTES
    from zen.simulation.engine import COACHING_MARKER, VOICE_STYLE
    style = VOICE_STYLE.replace("REFERENCE-AGENT SPEAKING STYLE", "SPEAKING STYLE")
    return "BUSINESS PROMPT\n" + SOP + COACHING_MARKER + style + "\n\nGUIDANCE LINES\n" + AGENT_NOTES


def test_profiles_differ_only_in_the_agent_prompt_key():
    import yaml
    from zen.paths import PROMPTS
    ps = yaml.safe_load((PROMPTS.parent / "registries/engine_profiles.yaml").read_text())["profiles"]
    a, b = dict(ps["zen-v3-gold"]), dict(ps["zen-v3-gold-b2"])
    assert b.pop("agent_prompt") == "b2" and "agent_prompt" not in a and a == b and a["gold"] is True and a["generator"] == "engine_v3"


def test_activation_is_by_profile_not_by_env(monkeypatch):
    from zen.simulation.opening import is_gold
    monkeypatch.delenv("ZEN_V3_GOLD", raising=False)
    monkeypatch.setenv("ZEN_PROFILE", "zen-v3-gold"); assert not B2.active() and is_gold()
    monkeypatch.setenv("ZEN_PROFILE", "zen-v3-gold-b2"); assert B2.active() and is_gold()
    monkeypatch.setenv("ZEN_PROFILE", "zen-v3"); assert not B2.active()


def test_the_removed_clauses_exist_verbatim_in_voice_style():
    from zen.simulation.engine import VOICE_STYLE
    assert all(c in VOICE_STYLE for c in B2.CLAUSES)             # a silent no-op removal would leave the conflict in


def test_conflict_removed_rules_added_sop_untouched(assembled):
    from zen.simulation.engine import AGENT_RULES_2, AGENT_RULES_TEXT
    out = B2.apply(assembled, "hi-IN"); flat = re.sub(r"\s+", " ", out)
    assert not any(c in out for c in B2.CLAUSES)
    assert "hand the floor back" not in flat and "check what they understood" not in flat and "offer the next step" not in flat
    assert AGENT_RULES_TEXT in out and AGENT_RULES_2 in out
    assert "Do not end every turn with a question" in flat and "consent to charges always stay complete" in flat    # the guard for required confirmations
    # required confirmations and read-backs before guarded actions are still in the assembled prompt, byte for byte
    assert SOP in out and out.count("explicit confirmation") == assembled.count("explicit confirmation") == 2
    assert out.startswith(assembled.split(B2.CLAUSES[0])[0])


def test_only_the_clauses_and_the_appended_tail_change(assembled):
    from zen.simulation.engine import AGENT_RULES_2, AGENT_RULES_TEXT
    out = B2.apply(assembled, "ta-IN"); stripped = assembled
    for c in B2.CLAUSES: stripped = stripped.replace(c, "")
    assert out == stripped + AGENT_RULES_TEXT + AGENT_RULES_2


def test_hindi_gets_a_ref2_ranges_line_tamil_gets_no_numbers(assembled):
    import json
    hi, ta = B2.apply(assembled, "hi-IN"), B2.apply(assembled, "ta-IN")
    assert "a tendency, not a rule" in hi and "a tendency, not a rule" not in ta and "Production agents in this language" not in ta
    r = json.loads(B2.REF2.read_text())["reference"]["hi"]["stats"]
    for k in ("q_kind_rate.consent", "q_kind_rate.missing_value", "question_ending_rate"):
        lo, hi_ = r[k]["ci95"]; assert f"{round(lo * 100)}-{round(hi_ * 100)}%" in hi


def test_the_wiring_is_in_the_gold_agent_assembly():
    import pathlib
    s = (pathlib.Path(__file__).resolve().parents[2] / "src/zen/engine/v3.py").read_text()
    assert "B2.active()" in s and "agent_system = B2.apply(agent_system, sit.language)" in s


def test_no_pro_question_instruction_remains(assembled):
    flat = re.sub(r"\s+", " ", B2.apply(assembled, "hi-IN"))
    assert not re.search(r"hand the floor back|one question, or a pause", flat)
