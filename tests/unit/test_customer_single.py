import asyncio
import json
from collections import Counter
from pathlib import Path

import pytest

from zen.providers.base import LLMResponse
from zen.schemas.checkpoint import Usage
from zen.simulation import customer_single as CS
from zen.simulation import engine as E
from zen.simulation.channel_det import DeterministicRealiser
from zen.simulation.runtime import Runtime
from zen.simulation.situation import load, situations_dir
from zen.simulation.transcript_format import production_format

run = asyncio.run
DRAW = {"length": {"lo": 2, "hi": 6}, "disclosure_budget": 0, "noise_allowed": ["none"]}
OK = {"perceived_agent_act": "asks time", "chosen_act": "answer", "disclosed_slots": ["time"], "clean_speech": "तीन बजे के बाद",
      "spoken_latin": "3 baje ke baad", "intention": None}


def chk(d=None, agent="कितने बजे आएँगे?", draw=DRAW, motivated=frozenset(), private=None, heard=()):
    return CS.check({**OK, **(d or {})}, private=private or {"constraints": ["3 बजे के बाद फ्री"]}, heard=list(heard), agent_played=agent, draw=draw, motivated=set(motivated))


def test_valid_and_schema():
    assert chk() == {"hard": [], "soft": []}
    assert set(CS.SCHEMA["required"]) == set(OK)
    assert CS.check({}, private={}, heard=[], agent_played="", draw=DRAW, motivated=set())["hard"]
    for bad in ({"chosen_act": "dance"}, {"disclosed_slots": ["shoe"]}, {"clean_speech": None}, {"clean_speech": ""}, {"spoken_latin": "3 बजे"},
                {"spoken_latin": ""}, {"chosen_act": "silent"}, {"clean_speech": '{"chosen_act"', "spoken_latin": "x"}):
        assert chk(bad)["hard"], bad


def test_disclosure_numbers_and_length():
    r = chk(agent="नमस्ते जी"); assert r["soft"] and not r["hard"]                          # time neither asked nor motivated: retry, then recorded
    assert any("budget" in x for x in chk(agent="नमस्ते जी", motivated={"time"})["soft"])
    assert not chk(agent="बताइए, आपके लिए क्या ठीक रहेगा?")["soft"]                         # a question covers one slot
    assert not chk(agent="नमस्ते जी", motivated={"time"}, draw={**DRAW, "disclosure_budget": 1})["soft"]
    assert not chk(agent="नमस्ते जी", motivated={"time"}, draw={**DRAW, "disclosure_budget": 1})["hard"]
    Q = {"clean_speech": "चार चार सात एक नंबर है", "spoken_latin": "4471 number hai", "disclosed_slots": []}
    assert chk(Q)["hard"]                                                                    # not persona, not heard
    assert not chk({"clean_speech": "चार चार सात एक नंबर है", "spoken_latin": "4471 number hai", "disclosed_slots": []}, heard=["agent: 4471 सही है?"])["hard"]
    assert any("not in your own facts" in x for x in chk({"spoken_latin": "45 baje ke baad"})["hard"])
    assert any("NO digits" in x for x in chk({"clean_speech": "मेरा नंबर 4507 है", "spoken_latin": "mera number 4507 hai"}, heard=["agent: 4507"])["hard"])
    assert any("not spoken" in x for x in chk({"clean_speech": "हाँ वही", "spoken_latin": "haan 4507", "disclosed_slots": []}, heard=["agent: 4507"])["soft"])
    assert not chk({"clean_speech": "पैंतालीस… zero सात", "spoken_latin": "4507", "disclosed_slots": []}, heard=["agent: 4507"])["hard"]
    long = {"clean_speech": "हाँ " * 12, "spoken_latin": "haan " * 12, "disclosed_slots": []}
    assert chk(long)["soft"] and not chk(long)["hard"]


def test_draws_match_target_cohort():
    sit = load(situations_dir() / "SYN-DC13210D.yaml")
    assert CS.draws(sit, 3) == CS.draws(sit, 3)
    b = CS.load_buckets()
    assert abs(sum(x["p"] for x in b) - 1) < 1e-9
    assert abs(sum(x["p"] for x in b if x["hi"] <= 3) - 0.26) < 1e-9
    cum = 0
    for x in b:                                        # the median falls in the 7-word bucket
        if cum + x["p"] >= .5:
            assert x["lo"] == x["hi"] == 7; break
        cum += x["p"]
    c = Counter(CS.draws(sit, t)["length"]["hi"] <= 3 for t in range(4000))
    assert abs(c[True] / 4000 - 0.26) < 0.03


class C:
    class p:
        profile = model = "fake"

    def __init__(self, cust):
        self.cust, self.reqs = cust, []

    async def complete(self, req):
        self.reqs.append(req)
        if req.stage == "customer_single":
            t = self.cust(len([r for r in self.reqs if r.stage == "customer_single"]), req)
        else:
            t = {"agent_turn": "जी मैं कल की सर्विस के बारे में बता रहा हूँ. आपका समय सुबह 10 बजे का है. क्या आपको यह समय ठीक लगेगा या बदलना है बताइए?", "director": '{"fire": null}'}[req.stage]
        return LLMResponse(t, [], Usage(), "fake", "fake")


def J(**k):
    return json.dumps({**OK, "disclosed_slots": [], "clean_speech": "हाँ ठीक है", "spoken_latin": "haan theek hai", **k}, ensure_ascii=False)


def go(monkeypatch, cust, turns=3):
    monkeypatch.setenv("ZEN_CUSTOMER_MODE", "single"); monkeypatch.setattr(E, "MAX_TURNS", turns)
    c = C(cust)
    rec = run(E.run_interactive(load(situations_dir() / "SYN-DC13210D.yaml"), "C", {k: c for k in ("customer", "agent", "director")}))
    return c, rec


def test_one_request_per_turn_and_played_text_only(monkeypatch):
    c, rec = go(monkeypatch, lambda n, r: J(), 4)
    assert not [r for r in c.reqs if r.stage in ("customer_turn", "customer_listen", "customer_realize", "recognition_realisation")]
    R = [r for r in c.reqs if r.stage == "customer_single"]
    turns = {r.metadata["ref"] for r in R}
    assert turns and all(len({x.system[:x.stable_prefix] for x in R}) == 1 for _ in R)
    asked = len(R); acted = [q for q in rec.requests if q["role"] == "customer"]
    assert asked == sum(q["retries"] + 1 for q in acted)
    for r in R:                                          # agent-private material never reaches the customer
        blob = r.system + "".join(m.content or "" for m in r.messages)
        assert "AGENT DEPLOYER" not in blob and "legitimate_outcomes" not in blob
    assert any(n.startswith("customer: customer-single/1; channel: channel-det/1") for n in rec.notes)
    stt = [e for e in rec.trace["events"] if e["type"] == "stt_final"]
    assert stt and all(not any("ऀ" <= ch <= "ॿ" for ch in e["text"]) for e in stt)
    assert any("transcript-format/2" in str(n) for n in rec.trace["provenance"]["notes"])


def test_retry_then_accept_and_fail_after_two_retries(monkeypatch):
    bad = J(clean_speech="नौ आठ सात छह वाला", spoken_latin="9876 wala")
    c, rec = go(monkeypatch, lambda n, r: bad if n == 1 else J(), 1)
    q = [x for x in rec.requests if x["role"] == "customer"]
    assert q and q[0]["retries"] >= 1
    with pytest.raises(E.RealisationFailed) as e:
        go(monkeypatch, lambda n, r: bad, 1)
    assert isinstance(e.value.__cause__, E.MalformedParticipantOutput)
    assert len([x for x in e.value.rec.responses if x["role"] == "customer"]) == CS.MAX_RETRIES + 1


def test_default_is_unchanged_and_bad_flag_fails(monkeypatch):
    monkeypatch.delenv("ZEN_CUSTOMER_MODE", raising=False); assert E.customer_mode() == "multi"
    monkeypatch.setenv("ZEN_CUSTOMER_MODE", "x")
    with pytest.raises(ValueError):
        E.customer_mode()


def _rt(designs=(), **ch):
    r = DeterministicRealiser("s"); rt = Runtime("hi-IN", {"line_quality": "good", "noise": "none", **ch}, 1, r, stochastic=False); rt.start(); return r, rt


def test_channel_is_format_2_on_stored_utterances():
    D = Path.home() / "zen_experiments/screening-hi10-20261122"
    fs = sorted(D.glob("SYN-*__C__a1.json"))[:3]
    if not fs:
        pytest.skip("stored calls not on this host")
    n = 0
    for f in fs:
        for e in json.loads(f.read_text())["trace"]["events"]:
            if e["type"] == "customer_speech" and (e.get("reference_text") or "").strip():
                r, rt = _rt(); r.say(e["reference_text"])
                parts = run(rt.customer_speech(e["reference_text"], []))
                want, got = production_format(e["reference_text"].replace("…", " "), "hi-IN", "2"), " ".join(parts)
                if not any(c.isdigit() for c in want):           # numeric turns may also vary in grouping or number words
                    assert got == want
                elif any(c.isdigit() for c in got):
                    assert "".join(c for c in got if not c.isspace()) == "".join(c for c in want if not c.isspace())
                n += 1
                assert all(not x.stt_errors for x in rt.events if x.type == "stt_final")
    assert n > 10


def test_channel_errors_are_deterministic_and_labelled():
    r = DeterministicRealiser("s")
    a = run(r.realise("x", "hi", [], {}, degrade="recognition_error")) if not r.say("booking 2301 hai") else None
    r.say("booking 2301 hai"); b = run(r.realise("x", "hi", [], {}, degrade="recognition_error"))
    assert a == b and r.changed and r.numeric["unsaid_values_received"]
    r.say("ek do teen char"); c = run(r.realise("x", "hi", [], {}, degrade="incomplete_input")); assert c[0] == "ek do"
    r.say("haan ji"); d = run(r.realise("x", "hi", [], {}, degrade=False)); assert d[0] == "haan ji" and not r.changed
    _, rt = _rt(); rt.stochastic = True; rt._p_recognition = lambda u: 1.0; rt._p_dropout = lambda: 0.0; rt._p = lambda k: 1.0 if k == "premature_endpoint" else 0.0
    rt.realiser.say("mera booking number 2301 hai ji bhaiya")
    parts = run(rt.customer_speech("मेरा बुकिंग नंबर 2301 है जी भैया", []))
    ev = [e for e in rt.events if e.type == "stt_final"]
    assert len(parts) == 2 and [x["type"] for x in ev[0].stt_errors] == ["numeric", "premature_endpoint"]


def test_barge_in_rates_config():
    r = CS.barge_in_rates(); assert r["source"] == "old_mode" and r["interrupt"] == pytest.approx(20 / 551) and r["backchannel"] == pytest.approx(47 / 551)
    with pytest.raises(ValueError):
        CS.barge_in_rates({"source": "calibration"})                 # the file has no denominator
    assert CS.barge_in_rates({"source": "calibration", "assistant_messages": 2920})["interrupt"] == pytest.approx(0.1)
    for bad in ({"source": "fixed"}, {"source": "fixed", "interrupt_rate": .9, "backchannel_rate": .9}, {"source": "z"}):
        with pytest.raises(ValueError):
            CS.barge_in_rates(bad)


def test_single_mode_produces_barge_in_on_a_seeded_run(monkeypatch):
    """Default (old-mode) rates, seeded: scan agent lines until the draw fires, through the real Runtime."""
    monkeypatch.setenv("ZEN_CUSTOMER_MODE", "single")
    monkeypatch.setattr(CS, "load_buckets", lambda: [{"lo": 1, "hi": 5, "p": 1.0}])
    c, rec = go(monkeypatch, lambda n, r: J(), 60)                       # long call, default rates, fixed situation seed
    ev = rec.trace["events"] if rec.trace else []
    types = [e["type"] for e in ev]
    assert types.count("barge_in") >= 1 and types.count("tts_interrupted") == types.count("barge_in")
    for e in ev:
        if e["type"] == "tts_interrupted":
            assert e["delivered_text"] and e["undelivered_text"]
            und = e["undelivered_text"]
            cuts = [r for r in c.reqs if r.stage == "customer_single" and "-cut" in r.metadata["ref"]]
            assert cuts and all("You cut in now" in r.messages[0].content for r in cuts)
    assert any(d["kind"] == "backchannel_no_cut" for d in rec.runtime_decisions)
    c2, rec2 = go(monkeypatch, lambda n, r: J(), 60)
    assert [e["type"] for e in rec2.trace["events"]] == types            # reproducible


def test_cut_request_never_contains_undelivered_text(monkeypatch):
    monkeypatch.setattr(CS, "barge_in_rates", lambda cfg=None: {"interrupt": 1.0, "backchannel": 0.0, "source": "test"})
    c, rec = go(monkeypatch, lambda n, r: J(), 2)
    und = next(e["undelivered_text"] for e in rec.trace["events"] if e["type"] == "tts_interrupted")
    cuts = [r for r in c.reqs if "-cut" in r.metadata.get("ref", "")]
    assert cuts and und not in cuts[0].messages[0].content


def test_injected_errors_are_tagged_designed_not_calibrated():
    _, rt = _rt(); rt.stochastic = True; rt._p_recognition = lambda u: 1.0; rt._p_dropout = lambda: 0.0; rt._p = lambda k: 1.0 if k == "premature_endpoint" else 0.0
    rt.realiser.say("mera booking number 2301 hai ji bhaiya"); run(rt.customer_speech("मेरा बुकिंग नंबर 2301 है जी भैया", []))
    errs = [x for e in rt.events if e.type == "stt_final" for x in e.stt_errors]
    assert len(errs) == 2 and all(x["source"] == "designed" and x["calibrated"] is False for x in errs)
    assert all(d["source"] == "designed" for d in rt.decisions if d["kind"] in ("premature_endpoint", "recognition"))
    _, rt = _rt(); rt.stochastic = True; rt._p_recognition = lambda u: 0.0; rt._p_dropout = lambda: 1.0
    run(rt.customer_speech("हाँ", [])); assert [e for e in rt.events if e.type == "no_input"][0].annotations["source"] == "designed"


def test_cohort_definition_recorded():
    import yaml
    t = yaml.safe_load(CS.CONFIG.read_text())["turn_length"]
    assert t["tail"] == "approximate" and "233 calls" in t["cohort_actually_used"]


def test_received_number_forms():
    import random
    from zen.simulation.channel_det import received_numbers
    from zen.validation.spoken_numbers import heard_values
    out = [received_numbers("BK 4507 hai", random.Random(i)) for i in range(600)]
    dig = [x for x in out if any(c.isdigit() for c in x)]
    assert 0.90 < len(dig) / 600 < 0.98 and {"BK 4507 hai", "BK 45 07 hai", "BK 4 5 0 7 hai"} == set(dig)
    for x in set(out):
        assert 4507 in {v for v, _ in heard_values(x)}, x          # whichever form, the agent could hear the value
    assert received_numbers("11,450 rupaye", random.Random(1)) == "11,450 rupaye" or "gyarah" in received_numbers("11,450 rupaye", random.Random(1))
    assert received_numbers("haan ji", random.Random(1)) == "haan ji"


def test_acts_offered_and_hold_gives_no_input(monkeypatch):
    sit = load(situations_dir() / "SYN-DC13210D.yaml"); acts = CS.caller_acts()
    assert set(acts) <= set(CS.ACTS)
    n = Counter(CS.offer(sit, t) for t in range(3000)); tot = sum(a["rate"] for a in acts.values())
    assert abs(1 - n[None] / 3000 - tot) < 0.04
    assert sum(CS.offer(sit, t, "आपका नंबर MH12 KX4507 है") == "ask_repeat" for t in range(3000)) > 1.5 * n["ask_repeat"]
    c, rec = go(monkeypatch, lambda k, r: J(chosen_act="hold", clean_speech="एक मिनट रुकिए", spoken_latin="ek minute rukiye"), 2)
    ty = [e["type"] for e in rec.trace["events"]]
    assert "no_input" in ty and ty.index("no_input") > ty.index("stt_final")
    q = [m.content for r in c.reqs if r.stage == "customer_single" for m in r.messages]
    assert q and not any("legitimate" in x for x in q)


def test_fault_mechanism_is_what_happened():
    from zen.qa.events import realised
    _, rt = _rt(); rt.realiser.say("ek do teen char")
    async def deg(*a, **k):
        return await DeterministicRealiser.realise(rt.realiser, *a[:4], degrade="incomplete_input")
    rt.realiser.realise = deg
    run(rt.customer_speech("एक दो तीन चार", []))
    e = next(x for x in rt.events if x.type == "stt_final")
    assert e.stt_errors[0]["mechanism"] == "tail_loss"
    f = realised({"trace": {"events": [x.model_dump() for x in rt.events]}})["faults"]
    assert f[0]["kind"] == "tail_loss"
