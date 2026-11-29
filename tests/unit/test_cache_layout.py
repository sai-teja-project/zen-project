"""cache-layout/1: block boundaries move, the text does not."""
import asyncio
import json
from pathlib import Path

import pytest

from zen.providers import adapters as A
from zen.providers.base import LLMRequest, LLMResponse
from zen.schemas.checkpoint import Message, Usage

EXP = Path.home() / "zen_experiments/screening-hi10-20261122"
CALLS = sorted(EXP.glob("SYN-*__C__a1.json"))[:3]
run = asyncio.run


def _body(monkeypatch, req):
    seen = {}

    async def post(url, headers, body, timeout):
        seen.update(body); return {"content": [{"type": "text", "text": "x"}], "usage": {}}
    monkeypatch.setattr(A, "_post", post)
    run(A.AnthropicProvider("p", {"model": "m", "prompt_caching": True})._call(req))
    return seen


def test_split_and_off(monkeypatch):
    r = LLMRequest("STABLE|dynamic", [Message(role="user", content="u")], stable_prefix=7)
    b = _body(monkeypatch, r)["system"]
    assert [x["text"] for x in b] == ["STABLE|", "dynamic"] and "cache_control" in b[0] and "cache_control" not in b[1]
    monkeypatch.setenv("ZEN_CACHE_LAYOUT", "0")
    assert [x["text"] for x in _body(monkeypatch, r)["system"]] == ["STABLE|dynamic"]
    monkeypatch.delenv("ZEN_CACHE_LAYOUT")
    assert len(_body(monkeypatch, LLMRequest("all", [], stable_prefix=3))["system"]) == 1
    assert len(_body(monkeypatch, LLMRequest("all", []))["system"]) == 1
    assert LLMRequest("a", []).cache_key("p") == LLMRequest("a", [], stable_prefix=1).cache_key("p")


@pytest.mark.skipif(len(CALLS) < 3, reason="stored calls not on this host")
def test_golden_full_prompt_unchanged_on_stored_calls(monkeypatch):
    from zen.simulation.engine import NOTES_MARK
    n = 0
    for f in CALLS:
        P = json.loads(f.read_text())["payloads"]
        for st in ("customer_turn", "agent_turn", "customer_listen"):
            X = [p for p in P if p["stage"] == st]
            pre = set()
            for p in X:
                s = p["system"]
                k = s.index(NOTES_MARK) if st == "customer_turn" else len(s) if st == "customer_listen" else min(len(q["system"]) for q in X) // 2
                msgs = [Message(**m) for m in p["messages"]]
                new = _body(monkeypatch, LLMRequest(s, msgs, stable_prefix=k)); old = _body(monkeypatch, LLMRequest(s, msgs))
                assert "".join(b["text"] for b in new["system"]) == "".join(b["text"] for b in old["system"]) == s
                assert {a: b for a, b in new.items() if a != "system"} == {a: b for a, b in old.items() if a != "system"}
                pre.add(new["system"][0]["text"]); n += 1
            assert len(pre) == 1, (f.name, st)
    assert n > 30


class _Client:
    """Records requests; answers as a minimal customer/agent."""
    class p:
        profile = "fake"; model = "fake"

    def __init__(self):
        self.reqs = []; self.k = 0

    async def complete(self, req):
        self.reqs.append(req); self.k += 1
        t = {"customer_turn": json.dumps({"state_update": {"learned": [f"fact {self.k}"]}, "mode": "reply", "utterance": f"हाँ ठीक है {self.k}"}, ensure_ascii=False),
             "customer_listen": '{"mode": "keep_listening"}',
             "agent_turn": f"जी बताइए, क्या मैं 5 बजे का समय देख लूँ? और आपकी गाड़ी का नंबर {self.k} भी चाहिए होगा, ठीक है ना?",
             "director": '{"fire": null}'}.get(req.stage, "{}")
        return LLMResponse(t, [], Usage(), "fake", "fake")


def test_prefix_identical_across_turns_in_a_real_engine_run(monkeypatch):
    from zen.simulation import engine as E
    from zen.simulation.situation import load, situations_dir
    monkeypatch.setattr(E, "FRAMING", "conversational"); monkeypatch.setattr(E, "MAX_TURNS", 5)
    c = _Client()
    rec = run(E.run_interactive(load(situations_dir() / "SYN-DC13210D.yaml"), "C", {k: c for k in ("customer", "agent", "director")}))
    assert rec.payloads
    for st, least in (("customer_turn", 3), ("agent_turn", 3), ("customer_listen", 2)):
        R = [r for r in c.reqs if r.stage == st]
        assert len(R) >= least, (st, len(R))
        assert all(r.stable_prefix and r.stable_prefix <= len(r.system) for r in R)
        assert len({r.system[:r.stable_prefix] for r in R}) == 1, st
        assert min(r.stable_prefix / len(r.system) for r in R) > 0.4
