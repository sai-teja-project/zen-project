"""stt-profile/1 (owner fix 4, 2026-12-01; amendment A7). Fixtures: per-turn script FEATURES (labels and counts, no text) of the GOLD-T5
calls (scripts/stt_script_features.py). No model calls."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.simulation import stt_profile as SP  # noqa: E402

CALLS = json.loads((Path(__file__).parent / "stt_script" / "gold_t5_features.json").read_text())["calls"]


@pytest.mark.parametrize("cid", ["P2601-000", "P2601-002", "P2601-005"])
def test_gold_t5_random_script_flips_fail(cid):
    assert SP.caller_violations(CALLS[cid]["caller"])


def test_gold_t5_008_is_consistent_romanised_and_passes():
    """The owner listed 008 among the flips; its stored turns are all Latin (a consistent romanised call), so it passes. Reported to the
    owner; not forced to fail."""
    assert SP.infer_profile(CALLS["P2601-008"]["caller"]) == "romanised" and SP.caller_violations(CALLS["P2601-008"]["caller"]) == []


def _feats(turns, profile, language="hi-IN"):
    st, out = {}, []
    for t in turns:
        s = SP.apply(t, language, profile, st); nat = sum(1 for w in s.split() if any(0x0900 <= ord(c) <= 0x097F for c in w))
        words = s.split(); low = [w.lower() for w in words]
        out.append({"label": "x", "native_tokens": nat, "latin_tokens": len(words) - nat, "words": len(words),
                    "english_sentence": SP.turn_kind(t) == "english_sentence", "id_or_number_only": SP.turn_kind(t) == "id_or_number"})
    return out


TURNS = ["मेरी गाड़ी की सर्विस कब है", "जी हाँ", "UP32AB1234", "can you please confirm the booking", "अच्छा ठीक है कल आऊँगा", "हाँ"]


@pytest.mark.parametrize("profile", ["native", "romanised", "mixed"])
def test_consistent_calls_pass_for_every_profile(profile):
    assert SP.caller_violations(_feats(TURNS, profile), profile) == []


def test_apply_is_deterministic_and_has_no_random_draw():
    assert [SP.apply(t, "hi-IN", "mixed", {}) for t in TURNS] == [SP.apply(t, "hi-IN", "mixed", {}) for t in TURNS]


def test_profile_assignment_follows_production_shares_and_is_tagged():
    hi, ta = SP.assign("hi-IN"), SP.assign("ta-IN")
    assert len(hi) == len(SP.DEPLOYMENTS) and sum(v == "romanised" for v in hi.values()) > sum(v == "mixed" for v in hi.values())
    assert SP.shares("hi-IN")[1]["evidence"] == "measured" and SP.shares("ta-IN")[1]["evidence"].startswith("borrowed")
    assert SP.shares("te-IN")[1]["evidence"] == "borrowed_from_hi_automotive" and ta


def test_gold_t5_011_agent_replies_with_no_native_script_fail():
    """011: six agent turns with no Tamil script at all fail A02.S03; no other GOLD-T5 agent turn fails."""
    fails = {c: [i + 1 for i, t in enumerate(v["agent"]) if t["a02s03_verdict"] == "fail"] for c, v in CALLS.items()}
    assert fails.pop("P2601-011") == [4, 5, 6, 7, 8, 9] and not any(fails.values())


@pytest.mark.parametrize("word", ["callback", "unapproved", "disburse"])
def test_rare_english_business_words_are_not_read_as_romanised(word):
    """GOLD-T5 false positives under the final rule: these English words inside a native sentence must pass."""
    assert SP.agent_turn_script(f"हम {word} करेंगे", "hi-IN")["verdict"] == "pass"


@pytest.mark.parametrize("text,lang,verdict", [
    ("उनकी बुकिंग", "hi-IN", "fail"), ("उनकी booking", "hi-IN", "pass"), ("booking ho gayi", "hi-IN", "fail"),        # owner KATs
    ("சர்வீஸ்", "ta-IN", "fail"), ("உங்க service ready ஆகும்", "ta-IN", "pass"),                                        # owner KATs
    ("आपकी booking confirm हो गई है", "hi-IN", "pass"), ("aapki booking confirm ho gayi hai", "hi-IN", "fail"),
    ("unga booking confirm aagiduchu sir", "ta-IN", "fail"), ("உங்க booking confirm ஆகிடுச்சு", "ta-IN", "pass"),
    ("Your booking is confirmed for tomorrow", "hi-IN", "fail"), ("OK sir", "hi-IN", "pass"),
    ("Your booking is confirmed for tomorrow", "en-IN", "pass"), ("Your booking आपकी is confirmed", "en-IN", "fail")])
def test_agent_turn_scoring(text, lang, verdict):
    assert SP.agent_turn_script(text, lang)["verdict"] == verdict


def test_listed_nativised_loanword_passes_only_when_approved():
    assert SP.agent_turn_script("சர்வீஸ்", "ta-IN")["verdict"] == "fail"                                    # unlisted
    r = SP.agent_turn_script("சர்வீஸ்", "ta-IN", nativised={"சர்வீஸ்"})
    assert r["verdict"] == "pass" and r["nativised"] == ["சர்வீஸ்"]
    from zen.meta.script_convention import approved_loanwords
    assert approved_loanwords("ta-IN") == set() and approved_loanwords("hi-IN") == set()                    # proposed, not approved


def test_convention_examples_obey_the_rule_and_are_not_behavioural_coaching():
    from zen.meta import validators as V
    from zen.meta.script_convention import convention_text, registry
    for loc, c in registry().items():
        assert len(c["examples"]) == 2 and all(SP.agent_turn_script(e, loc)["verdict"] == "pass" for e in c["examples"]), loc
        assert V.behavioural_instructions(convention_text(loc)) == [], loc


def test_convention_must_be_in_both_prompt_texts():
    from zen.fixtures import meta_mocks as M
    from zen.meta import validators as V
    from zen.meta.schemas import PromptVersion
    from zen.meta.script_convention import convention_text
    ps = {(p["deployment_id"], p["kind"]): PromptVersion.model_validate(p) for p in M.prompts()}
    prod, zen = ps[("DEP-M-SERVICE", "production_prompt")], ps[("DEP-M-SERVICE", "zen_prompt")]
    assert V.prompt_pair_problems(prod, zen) == []
    cut = zen.model_copy(update={"text": zen.text.replace(convention_text("ta-IN"), "")})
    assert any("not in the prompt text" in x for x in V.prompt_pair_problems(prod, cut))
