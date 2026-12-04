"""correctness-1 prompt tests (profile zen-v3-gold-c1): no prompt line ends mid-word; length target distribution; business lines kept; agent text edits."""
import sys, statistics
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))


@pytest.fixture(autouse=True)
def _c1(monkeypatch):
    monkeypatch.setenv("ZEN_PROFILE", "zen-v3-gold-c1")


def test_clip_never_cuts_mid_word():
    from zen.engine import correctness1 as C1
    for s in ("Callers refer back briefly and ask ordinary questions about cost, timing and whether something is really needed. They may accept it.",
              "ग्राहक अक्सर पूरा अनुरोध नहीं बताते और कई बार एक या दो शब्दों में जवाब देते हैं जबकि एजेंट विस्तार से बताता है",
              "கிறது become புரியுது தெரியுது என்று சொல்லுவார்கள் வாடிக்கையாளர்கள் பொதுவாக சுருக்கமாக பேசுவார்கள்"):
        for n in range(5, len(s) + 3):
            out = C1.clip(s, n)
            assert s.startswith(out) and (len(out) == len(s) or s[len(out)] in " ,;:-"), (n, out)


def test_style_slice_keeps_whole_lines_only_and_no_length_lines():
    from zen.engine import correctness1 as C1
    from zen.linguistics import guidance as G
    for lang in ("hi-IN", "ta-IN"):
        raw = G.for_customer(lang, "automotive", [], None, english_terms=[]).text; src = set(raw.splitlines())
        out = C1.style_lines(raw)
        assert out and all(l in src for l in out.splitlines()), lang
        assert len(out) <= 1500 and "one or two words" not in out and "answers are short" not in out and "phone agent" not in out.lower()


def test_guidance_skill_lines_end_at_a_word_boundary_under_the_profile():
    from zen.linguistics import guidance as G
    for lang in ("hi-IN", "ta-IN"):
        for rec in (G.for_customer(lang, "automotive", [], None, english_terms=[]), G.for_agent(lang, "automotive", [], english_terms=["service"], seed=1, whole_call=True)):
            sk = {s["principle"].split(". ")[0] for s in G._skills(lang, {"shared", "agent", "domain", "customer"})} if hasattr(G, "_skills") else set()
            for l in rec.text.splitlines():
                if not l.startswith("- ") or l.startswith("- «"): continue
                body = l[2:]
                full = next((p for p in sk if p.startswith(body)), None)
                if full is not None: assert len(full) == len(body) or full[len(body)] in " ,;:-", (lang, body[-30:])


def test_length_target_matches_the_production_band_per_move():
    from zen.engine import correctness1 as C1
    cases = {"consent": "क्या मैं कर दूँ?", "ack": "सोमवार या मंगलवार?", "id_giving": "आपका बुकिंग नंबर बताइए?", "statement": "आपकी बुकिंग एक्टिव है।"}
    for lang in ("hi-IN", "ta-IN"):
        for mv, txt in cases.items():
            ts = [C1.length_target(f"P{i}", i % 25 + 1, lang, txt) for i in range(4000)]; m = ts[0]
            assert m["move"] == mv
            xs = sorted(t["target"] for t in ts)
            assert abs(statistics.median(xs) - m["median"]) <= 1, (lang, mv)
            assert abs(xs[int(0.9 * len(xs))] - m["p90"]) <= max(1, 0.1 * m["p90"]), (lang, mv)


def test_agent_edits_keep_handover_and_tool_failure_behaviour():
    from zen.engine import correctness1 as C1
    base = ("- Keep every fact exactly as the tools returned it; if something is unknown, say so briefly and offer the next step.\n"
            "- If a tool call fails or times out, never claim it succeeded; retry with the same idempotency key, or tell the caller what happens next.\n"
            "- Talk the way a good human agent talks on the phone: respond to what the caller just said, give what they need for the\n"
            "  next step, then hand the floor back (one question, or a pause for them to react). One question at a time.\n"
            "- Keep each reply short enough to say aloud: usually one to three short sentences. No lists, markdown, emojis or URLs.\n"
            "\n\nCALL HANDLING (deployment speaking style): you are on a live phone call. Speak in short turns. When the call is finished, end your closing line with <end_call/>.")
    out = C1.apply_agent(base, "hi-IN")
    assert "say what happens next" in out and "offer the next step" not in out and "tell the caller what happens next" in out        # tool-failure line kept
    assert "unless the caller sounds confused or says they did not understand" in out
    assert "OUT OF SCOPE OR UNKNOWN" in out and "a transfer to the human team or a callback" in out
    assert "emojis or URLs" in out
    assert "no pending request or open question" in out and "at most once in the whole call, only after the goal is done" in out and "never ask it again" in out        # correctness-1/2 finish rule
    assert "hand the floor back" not in out


def test_c1_agent_prompt_still_satisfies_every_spec_rule_the_control_prompt_satisfies():
    """regression for the first c1 call (spec_rule_mismatch A01.S01): spec-rule agreement reads only the part before the deployer coaching marker."""
    import json, re, yaml
    from zen.engine import correctness1 as C1
    from zen.simulation.engine import COACHING_MARKER
    rules = yaml.safe_load((ROOT / "registries/evaluation/spec_rules.yaml").read_text())["checks"]
    calls = [ROOT / "tests/gate_kats/fp_t2/P2001-010.call.json"]
    base = json.loads(calls[0].read_text())["trace"]["agent_system_prompt"]
    for lang in ("hi-IN", "ta-IN"):
        new = C1.apply_agent(base, lang)
        zen_old, zen_new = base.split(COACHING_MARKER)[0].lower(), new.split(COACHING_MARKER)[0].lower()
        for name, r in rules.items():
            if r.get("per_tool") or r.get("per_field") or not r.get("any_of"): continue
            if any(re.search(x, zen_old, re.I) for x in r["any_of"]):
                assert any(re.search(x, zen_new, re.I) for x in r["any_of"]), (lang, name, r["rule"])
        assert COACHING_MARKER in new and "one point per turn" in zen_new


def test_statement_draw_matches_the_ref2_reference_the_quality_floor_measures():
    """correctness-1/3 (owner 2026-12-04): the c1 statement draw is independent-checked against the REF-2 reference values (not against the loader's own numbers):
    hi/automotive statement median 7 / p90 20 (floor band 19-22), ta fallback 6 / 10; the unfiltered all-domain cadence (p90 33) is no longer the statement source."""
    import json, statistics
    from pathlib import Path
    from zen.engine import correctness1 as C1
    ref = json.loads((Path(__file__).resolve().parents[2] / "registries/linguistic/production_aggregates/ref2_reference_v2.json").read_text())["reference"]
    for lang, key in (("hi-IN", "hi"), ("ta-IN", "ta")):
        med = ref[key]["stats"]["caller_words.statement.median"]["value"]; p90 = ref[key]["stats"]["caller_words.statement.p90"]["value"]
        ts = sorted(C1.length_target(f"P{i}", i % 25 + 1, lang, "अपनी समस्या बताइए।")["target"] for i in range(6000))
        assert abs(statistics.median(ts) - med) <= 1, (lang, med)
        assert abs(ts[int(0.9 * len(ts))] - p90) <= max(1, 0.1 * p90), (lang, p90)
    assert C1.ref2_statement("hi-IN")["p90"] == 20 and C1.length_target("P1", 3, "hi-IN", "अपनी समस्या बताइए।")["p90"] == 20


def test_question_rule_matches_production_rate_and_mix():
    """correctness-1/4 (owner 2026-12-04): production question_ending is 0.534-0.623 (hi/automotive), so the rule says about half; consent is rare (0.03), missing_value is the main kind (0.295)."""
    from zen.engine import correctness1 as C1
    t = C1.call_handling("hi-IN")
    assert "about half of your turns end in a question" in t and "most turns do not end in a question" not in t
    assert "never ask two consent or permission questions back to back" in t and "do not ask permission for something the caller asked you to do" in t
    assert "Permission and check-in questions are rare" in t
