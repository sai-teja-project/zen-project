"""Shared test helpers: the mock catalog as typed objects. Edges get a TEST-FIXTURE approval so the walker can run; this is not an
owner approval and never leaves the tests."""
import datetime as dt

from zen.fixtures import meta_mocks as M
from zen.meta import locale as L
from zen.meta.compiler import Catalog
from zen.meta.schemas import Approval, Deployment, Domain, PromptVersion, Scenario, SituationTemplate, ToolSpec, TransitionEdge, UseCase

CALL_DATE = dt.date(2026, 12, 7)
TEST_APPROVAL = {"status": "approved", "approval": Approval(by="test-fixture", at="2026-12-01T00:00:00", batch="TEST").model_dump()}


def catalog(bad_zen=False, approve_edges=True) -> Catalog:
    edges = [TransitionEdge.model_validate({**e, "prov": TEST_APPROVAL if approve_edges else e["prov"]}) for e in M.edges()]
    return Catalog(domain=Domain.model_validate(M.domain()), use_cases=[UseCase.model_validate(x) for x in M.use_cases()],
                   scenarios=[Scenario.model_validate(x) for x in M.scenarios()], tools=[ToolSpec.model_validate(x) for x in M.tools()],
                   templates=[SituationTemplate.model_validate(x) for x in M.templates()], edges=edges,
                   deployments=[Deployment.model_validate(x) for x in M.deployments()],
                   prompts=[PromptVersion.model_validate(x) for x in M.prompts(bad_zen)])


def packs() -> dict:
    return {loc: L.merge_authored(L.build_pack(loc), {**M.locale_phrasing(loc), "_source": "mock-meta-author (test)"}) for loc in ("hi-IN", "ta-IN")}
