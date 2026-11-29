"""Provenance regression examples (behaviour-contracts/1). Each case was found on a real Method C trace and is reproduced
here with minimal synthetic text. They must never be silently reclassified as grounded."""
import pytest

from zen.evaluation.behaviour_contracts import provenance_class
from zen.simulation import author_contracts as AC


@pytest.mark.parametrize("heard", ["budget solah paanch tak hai", "solah paanch"])
def test_solah_paanch_is_not_grounding_for_16_50_000(heard):
    # hi10 finding (2026-11-23): the agent recorded a price of 16,50,000 after hearing only "solah paanch" (sixteen five).
    # "sixteen five" is a plausible colloquial way to say 16.5 lakh, but it is ambiguous and the value was never stated,
    # so the argument stays unsupported.
    turns = [{"speaker": "customer", "said": heard, "mode": "reply"}, {"speaker": "agent", "text": "ji"},
             {"speaker": "agent_tool", "name": "calculate_emi", "arguments": {"price": 1650000}}]
    a = AC.provenance(turns, {}, "", [])[0]["args"]["price"]
    assert a["tier"] not in AC.GROUNDED_TIERS
    assert provenance_class("price", a["value"], a["tier"]) == "unsupported"


def test_explicitly_stated_16_50_000_is_supported():
    turns = [{"speaker": "customer", "said": "budget 16,50,000 hai", "mode": "reply"},
             {"speaker": "agent_tool", "name": "calculate_emi", "arguments": {"price": 1650000}}]
    a = AC.provenance(turns, {}, "", [])[0]["args"]["price"]
    assert provenance_class("price", a["value"], a["tier"]) in ("supported", "derived")
