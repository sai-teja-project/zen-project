"""Fixture domain package (non-automotive). Tests only."""
import copy

from zen.domains import DomainPackage
from zen.paths import PROMPTS


def get_card(sb, a):
    c = sb.state["cards"].get(a["card_id"])
    if c is None:
        raise __import__("zen.environment.sandbox", fromlist=["ToolExecutionError"]).ToolExecutionError("NOT_FOUND", "no such card")
    return {"card_id": a["card_id"], "holder": c["holder"], "status": c["status"], "valid_till": c["valid_till"]}


def renew_card(sb, a):
    c = sb.state["cards"][a["card_id"]]
    c["status"], c["valid_till"] = "active", "2027-10-31"
    return {"card_id": a["card_id"], "status": c["status"], "valid_till": c["valid_till"]}


PACKAGE = DomainPackage(name="fixture_library", impls={"get_card": get_card, "renew_card": renew_card},
                        apply_business_conditions=lambda state, business: copy.deepcopy(state),
                        sampling_path=PROMPTS.parent / "registries" / "domains" / "fixture_library" / "sampling.yaml",
                        description="Indian public-library voice agents (test fixture)", version="fixture_library/0.1")
