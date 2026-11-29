import asyncio
import json
from pathlib import Path

import pytest

from zen.providers import costs
from zen.providers.base import Client, Ledger, LLMRequest, LLMResponse, Provider
from zen.schemas.checkpoint import Message, Usage

EXP = Path.home() / "zen_experiments"
EXPECT = json.loads((Path(__file__).parents[1] / "fixtures/snapshot_cost_tables.json").read_text())
SRC = {"mc10": {"situation_synthesis": "engine-w-mc10-20261123/api_ledger.jsonl", "whole_call_author": "engine-w-mc10-20261123/api_ledger.jsonl",
                "*": "engine-w-mc10-20261123/downstream/api_ledger.jsonl"},
       "hi10": {"situation_synthesis": "hi10-20261122/api_ledger.jsonl", "gen": "screening-hi10-20261122/api_ledger.jsonl",
                "*": "hi10-20261122/downstream/api_ledger.jsonl"}}
GEN = {"Agent turns", "Customer turns", "Customer listen", "Customer realise", "Recognition", "Self-check (agent view)", "Logic review"}


@pytest.mark.parametrize("run", ["mc10", "hi10"])
def test_reproduces_snapshot_tables(run):
    if not (EXP / SRC[run]["*"]).exists():
        pytest.skip("stored ledgers not on this host")
    assert len(EXPECT[run]) == (8 if run == "mc10" else 13)
    for e in EXPECT[run]:
        src = SRC[run].get("gen") if e["label"] in GEN else SRC[run].get(e["stage"], SRC[run]["*"])
        got = costs.aggregate(costs.rows(EXP / src), "stage")[(e["stage"],)]
        for k in ("requests", *costs.TOK):
            assert got[k] == e[k], (run, e["label"], k)
        assert f"{got['usd']:.3f}" == e["usd3"], (run, e["label"], got["usd"])
        assert got["retries"] == 0


class _P(Provider):
    kind = "fake"

    async def _call(self, req):
        return LLMResponse("x", [], Usage(input_tokens=1000, output_tokens=100, cached_tokens=600, cache_write_tokens=100, reasoning_tokens=40),
                           "served-x", self.profile, raw={"id": "1", "_http": {"deployment_id": "dep1"}})


def test_row_fields_and_disjoint_cost(tmp_path):
    p = _P("prof", {"model": "alias-a", "pricing": {"input_per_mtok": 2, "cached_input_per_mtok": .1, "cache_write_per_mtok": 2.5, "output_per_mtok": 10}})
    c = Client(p, ledger=Ledger(tmp_path / "l.jsonl"))
    asyncio.run(c.complete(LLMRequest("s", [Message(role="user", content="u")], stage="customer_turn", metadata={"ref": "SYN-ABCDEF01-C-cust-1"})))
    r = costs.rows(tmp_path / "l.jsonl")[0]
    assert (r["ledger_version"], r["role"], r["alias"], r["served_model"], r["batch"], r["retry_index"]) == ("ledger/2", "customer", "alias-a", "deployment:dep1", False, 0)
    assert r["cost_usd"] == pytest.approx((300 * 2 + 600 * .1 + 100 * 2.5 + 100 * 10) / 1e6) and r["cost_inr"] == pytest.approx(r["cost_usd"] * 100)
    g = costs.aggregate([r, {"stage": "recognition_realisation", "cost_usd": 1}], "trace")
    assert g[("SYN-ABCDEF01",)]["requests"] == 2          # no ref -> inherits the preceding call


def test_item_attribution():
    assert costs.item_of({"ref": "downstream|x/y|judge|SIM-0123456789abcdef-OPP-ab12#0"}) == "SIM-0123456789abcdef-OPP-ab12"
    assert costs.trace_of({"ref": "downstream|calls/SYN-2E7A3ED5__W__a1|judge|z"}) == "SYN-2E7A3ED5"
