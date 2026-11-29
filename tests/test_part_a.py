import asyncio, json, types
import pytest
from zen.simulation import customer_single as CS, engine as E, persona as P
from zen.simulation.situation import load, situations_dir, build
from tests.test_engine_hold import Fake, cust


def test_personas_never_repeat_and_default_to_own_decision():
    p = P.draw("b", 20)
    assert len({x["name"] for x in p}) == 20 and "spouse" in P.block(p[0]) and {x["temperament"] for x in p} == set(P.TEMPER)


def test_speech_form():
    assert CS.speech_form("haan ji theek hai", "haan ji theek hai") and not CS.speech_form("ok", "ok") and not CS.speech_form("हाँ, booking है", "haan booking hai")
    assert CS.speech_form("नंबर तेइस चालीस है", "number 2301 hai") and not CS.speech_form("दो तीन शून्य एक", "2301")


def test_heldout_lengths(monkeypatch):
    monkeypatch.setenv("ZEN_CUSTOMER_LENGTH", "heldout"); b = CS.load_buckets()
    assert abs(sum(x["p"] for x in b) - 1) < .01 and .3 < sum(x["p"] for x in b if x["hi"] <= 3) < .4


def test_world_uses_the_persona_name():
    s = load(situations_dir() / "SYN-EB9F4C0B.yaml"); s.config = {"customer": {"name": "Zoya Nigam"}}
    assert "Zoya Nigam" in build(s).agent_system_prompt


def test_words_sent_with_a_tool_call_are_spoken_before_it_runs(monkeypatch):
    for k, v in {"ZEN_CUSTOMER_MODE": "single", "ZEN_CUSTOMER_GUARD": "integrity", "ZEN_SILENCE_MODE": "typed", "ZEN_TRANSCRIPT_FORMAT": "2", "ZEN_SIM_RUN_ID": "t"}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(E, "AGENT_RULES", "1")

    class A(Fake):
        async def complete(self, req):
            r = await super().complete(req); r.tool_calls = [{"id": "x1", "name": "check_rsa_coverage", "arguments": {"registration": "UP32EF2210"}}] if self.n == 1 else []
            return r
    ag = A(lambda n, r: "जी, देखता हूँ।" if n == 1 else "cover खत्म है।" if n == 2 else "धन्यवाद।<end_call/>")
    rec = asyncio.run(E.run_interactive(load(situations_dir() / "SYN-EB9F4C0B.yaml"), "C", {"customer": Fake(cust), "agent": ag, "director": Fake(lambda n, r: json.dumps({"fire": None, "reason": ""}))}))
    ty = [e["type"] for e in rec.trace["events"] if e["type"] in ("agent_generated", "tool_call", "tool_result", "customer_speech")]
    i = ty.index("tool_call"); assert ty[i - 1] == "agent_generated" and ty[i + 1] == "tool_result" and ty[i + 2] == "agent_generated"
