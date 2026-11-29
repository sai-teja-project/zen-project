import asyncio
import json

import pytest

from zen.providers import governor, hygiene
from zen.providers.base import BudgetExhausted, Client, Ledger, LLMRequest, LLMResponse, Provider, ProviderConfigError, load_profiles, make_provider
from zen.schemas.checkpoint import Message, Usage

NET = {"provider": "openai_compat", "base_url": "http://x"}


@pytest.mark.parametrize("m", ["smart-router", "claude-opus-anthropic", "claude-opus-5-5", "Claude-OPUS-x", "claude-fable-anthropic", "fable-5", "claude-sonnet-5",
                               "deepseek-v4-flash-fireworks", "minimax-m3-fireworks", "glm-5p3-flash-fireworks", "deepseek-v4-flash-isoquant", "gpt-9", "deepseek-v4.1-flash-or"])
def test_blocked(m):
    with pytest.raises(ProviderConfigError):
        make_provider("x", {"x": {**NET, "model": m}})
    if (hygiene.BLOCKED_RE.search(m) or m in hygiene.BLOCKED) and m not in hygiene.CANDIDATE_ONLY:   # amendment 2026-11-27
        with pytest.raises(ProviderConfigError):
            make_provider("candidate-x", {"candidate-x": {**NET, "model": m}})


@pytest.mark.parametrize("m", sorted(hygiene.ALLOWED))
def test_allowed(m):
    assert make_provider("x", {"x": {**NET, "model": m}}).model == m


def test_deepseek_only_pinned(monkeypatch):
    monkeypatch.setenv("ZEN_DEEPSEEK_CANARY_ONLY", "1")   # integrity hold 2026-11-29: pinning still checked in canary mode
    for pv, ok in (({"order": ["A"], "allow_fallbacks": False}, True), ({"order": ["A"]}, False), ({}, False)):
        c = {"x": {**NET, "model": "deepseek-v4.1-flash-or", "params": {"provider": pv}}}
        if ok:
            make_provider("x", c)
        else:
            with pytest.raises(ProviderConfigError):
                make_provider("x", c)


def test_no_blocked_alias_in_shipped_profiles():
    for n, c in load_profiles().items():
        m = c.get("model") or ""
        if n.startswith("candidate-") and m in hygiene.CANDIDATE_ONLY: continue    # amendment 2026-11-27: evaluated subject only
        if n in hygiene.ENGINE_OPUS_PROFILES and m in hygiene.CANDIDATE_ONLY: continue   # GOLD-T1 amendment 2026-11-29
        assert not hygiene.BLOCKED_RE.search(m) and m not in hygiene.BLOCKED, n


def test_gemma_never_gets_tools():
    with pytest.raises(ProviderConfigError):
        hygiene.check_tools("gemma-4-26b-full", [{"name": "t"}])
    hygiene.check_tools("gemma-4-26b-full", [])


def test_family_separation():
    ok = {"discovery": "gemini-3.7-flash", "item_review": "claude-sonnet-anthropic", "valid_variant_writer": "claude-sonnet-anthropic", "judge": "gemini-3.7-flash",
          "mutation": "claude-sonnet-anthropic", "training_teacher": "claude-sonnet-anthropic", "training_quality_judge": "gemini-3.7-flash"}
    assert not hygiene.check_family_separation(ok)
    for r, m in (("item_review", "gemini-3.7-flash"), ("judge", "claude-sonnet-anthropic"), ("training_quality_judge", "claude-sonnet-anthropic")):
        assert hygiene.check_family_separation({**ok, r: m})
    with pytest.raises(ProviderConfigError):
        hygiene.require_family_separation({**ok, "judge": "claude-sonnet-anthropic"})


class P(Provider):
    kind = "fake"
    n = 0

    async def _call(self, req):
        P.n += 1; return LLMResponse("x", [], Usage(input_tokens=10, output_tokens=100000), "m", self.profile, raw={})


def test_governor_stops_before_the_cap(tmp_path, monkeypatch):
    monkeypatch.setenv("ZEN_BUDGET_LEDGER_DIRS", str(tmp_path)); monkeypatch.setenv("ZEN_SPEND_CAP_USD", "2.5")
    P.n = 0
    c = Client(P("p", {"model": "m", "pricing": {"input_per_mtok": 1, "output_per_mtok": 10}}), ledger=Ledger(tmp_path / "a" / "api_ledger.jsonl"))
    q = LLMRequest("s", [Message(role="user", content="u")], max_tokens=100000)
    asyncio.run(c.complete(q)); asyncio.run(c.complete(q))
    with pytest.raises(BudgetExhausted):
        asyncio.run(c.complete(q))
    assert P.n == 2 and governor.spent() == pytest.approx(2.0, abs=.01)
    assert json.loads((tmp_path / "GOVERNOR_INFLIGHT.json").read_text()) == {}
    rows = [json.loads(l) for l in (tmp_path / "a/api_ledger.jsonl").read_text().splitlines()]
    assert rows[-1]["not_sent"] is True


def test_parallel_requests_cannot_jointly_pass_the_cap(tmp_path, monkeypatch):
    monkeypatch.setenv("ZEN_BUDGET_LEDGER_DIRS", str(tmp_path)); monkeypatch.setenv("ZEN_SPEND_CAP_USD", "2.5"); P.n = 0
    c = Client(P("p", {"model": "m", "pricing": {"output_per_mtok": 10}}), ledger=Ledger(tmp_path / "api_ledger.jsonl"), concurrency=8)
    q = LLMRequest("s", [Message(role="user", content="u")], max_tokens=100000)

    async def go():
        return await asyncio.gather(*(c.complete(q) for _ in range(6)), return_exceptions=True)
    r = asyncio.run(go())
    assert sum(isinstance(x, BudgetExhausted) for x in r) == 4 and P.n == 2


def test_situation_reuse(tmp_path, monkeypatch):
    from zen.simulation import synthesis as SY
    calls = []

    async def syn(a, l, n, client, seed=0, target_sub_axes=None):
        calls.append(n); bad = len(calls) == 1
        return [{"situation": None if bad else {"id": "S", "seed": 500}, "problems": ["x"] if bad else []}]
    monkeypatch.setattr(SY, "synthesize", syn)
    go = lambda t=("A05.S02",): asyncio.run(SY.synthesize_one("AUT-ARCH-RESCHEDULE", "hi-IN", None, tmp_path, target_sub_axes=list(t)))
    r = go(); assert calls == [1, 1] and r["reused"] is False and len(r["rejected_first"]) == 1
    seeds = {r["engine_seed"]} | {go()["engine_seed"] for _ in range(7)}
    assert calls == [1, 1] and len(seeds) == 8                      # 8 uses, one synthesis
    go(); assert len(calls) == 3                                    # cap reached -> new proposal
    go(("A03.S01",)); assert len(calls) == 4                        # other targets -> other fingerprint


def test_opus_allowed_only_as_candidate():
    import pytest
    from zen.providers.base import ProviderConfigError
    from zen.providers.hygiene import check_alias
    check_alias("candidate-claude-opus", {"provider": "openai_compat"}, "claude-opus-anthropic")      # evaluated subject: allowed
    for role in ("litellm-opus", "judge-opus", "author-opus"):
        with pytest.raises(ProviderConfigError):
            check_alias(role, {"provider": "openai_compat"}, "claude-opus-anthropic")
    with pytest.raises(ProviderConfigError):
        check_alias("candidate-glm", {"provider": "openai_compat"}, "glm-5p3-flash-fireworks")        # still served by Gemini
