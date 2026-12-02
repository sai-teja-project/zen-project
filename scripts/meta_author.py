"""M-META authoring script (Phase 0: mock profiles only, ₹0).

Runs every catalog layer (domain, use cases, tools, scenarios, situation templates, unobserved transitions, deployments, prompts,
locale phrasing) through author -> schema/validators -> reviewer (different family), keeping every attempt; compiles sample
CallInfos from the resulting (mock) catalog; renders the observability page.

Phase 0 guard: any non-mock profile is refused (no paid calls until the owner approves a budget). Phase 1 removes the guard only
with --budget-approved <file> naming the owner's approval.

Usage: meta_author.py --out ~/zen_experiments/m-meta-phase0/mock_run [--alarm-demos]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.live import meta_page as MP  # noqa: E402
from zen.meta import locale as L  # noqa: E402
from zen.meta.authoring import AlarmStop, Run, run_sync  # noqa: E402
from zen.meta.compiler import Catalog, compile_pair  # noqa: E402
from zen.meta.ledger import CoverageLedger  # noqa: E402
from zen.meta.schemas import (Approval, Deployment, Domain, PromptVersion, Scenario, SituationTemplate, ToolSpec, TransitionEdge,  # noqa: E402
                              UseCase)

PLAN = [("domain", 1, []), ("use_cases", 2, ["catalog.yaml AUT-01..06"]), ("tools", 10, ["tools.yaml (25)"]), ("scenarios", 4, ["UC + tools"]),
        ("situation_templates", 4, ["SC-M1", "SC-M2", "SC-M4", "SC-M3"]), ("unobserved_transitions", 2, ["SC-M1..4"]), ("deployments", 2, ["UC + tools"]),
        ("prompts", 4, ["production_prompt", "zen_prompt", "production_prompt", "zen_prompt"]), ("locale_phrasing", 2, ["hi-IN", "ta-IN"])]


def catalog_from(reg: list[dict], test_approve_edges: bool) -> tuple[Catalog, dict]:
    by: dict[str, list[dict]] = {}
    for g in reg: by.setdefault(g["layer"], []).append(g["item"])
    from zen.fixtures import meta_mocks as M
    edges = [TransitionEdge.model_validate(e) for e in M.edges() if e["evidence"] == "production_observed"] + [TransitionEdge.model_validate(e) for e in by.get("unobserved_transitions", [])]
    if test_approve_edges:      # DEMO ONLY: mock edges get a demo approval so the walker runs; never an owner approval
        edges = [e.model_copy(update={"prov": e.prov.model_copy(update={"status": "approved", "approval": Approval(by="phase0-demo (not owner)", at=dt.datetime.now().isoformat(timespec="seconds"), batch="DEMO")})}) for e in edges]
    cat = Catalog(domain=Domain.model_validate(by["domain"][0]), use_cases=[UseCase.model_validate(x) for x in by["use_cases"]],
                  scenarios=[Scenario.model_validate(x) for x in by["scenarios"]], tools=[ToolSpec.model_validate(x) for x in by["tools"]],
                  templates=[SituationTemplate.model_validate(x) for x in by["situation_templates"]], edges=edges,
                  deployments=[Deployment.model_validate(x) for x in by["deployments"]], prompts=[PromptVersion.model_validate(x) for x in by["prompts"]])
    packs = {}
    for x in by.get("locale_phrasing", []):
        packs[x["locale"]] = L.merge_authored(L.build_pack(x["locale"]), {**{k: v for k, v in x.items() if k not in ("_prov", "prov")}, "_source": "mock-meta-author run"})
    return cat, packs


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--author", default="mock-meta-author")
    ap.add_argument("--reviewer", default="mock-meta-reviewer"); ap.add_argument("--cap-usd", type=float, default=0.0)
    ap.add_argument("--alarm-demos", action="store_true"); ap.add_argument("--pairs", type=int, default=3); a = ap.parse_args()
    for p in (a.author, a.reviewer):
        if not p.startswith("mock-"): sys.exit(f"Phase 0 guard: {p} is not a mock profile; no paid calls until the owner approves a budget")
    out = Path(a.out).expanduser()
    if out.exists(): shutil.rmtree(out)
    nofilter = None
    for layer, n, refs in PLAN:
        run_sync(Run(layer=layer, author=a.author, reviewer=a.reviewer, run_dir=out, cap_usd=a.cap_usd, n_items=n, refs=refs, privacy_check=nofilter))
    if a.alarm_demos:
        for au, rv, lab, layer in [("mock-meta-author-bad", a.reviewer, "alarm_schema", "tools"), (a.author, "mock-meta-reviewer-reject", "alarm_reject", "tools")]:
            try: run_sync(Run(layer=layer, author=au, reviewer=rv, run_dir=out / lab, cap_usd=a.cap_usd, n_items=8))
            except AlarmStop as e: print("alarm (expected):", e)
        try: run_sync(Run(layer="tools", author=a.author, reviewer=a.reviewer, run_dir=out / "alarm_privacy", cap_usd=a.cap_usd, n_items=2,
                          privacy_check=lambda t: [{"count": 1, "note": "demo hit"}]))
        except AlarmStop as e: print("alarm (expected):", e)
    reg = MP._rows(out / "registry.jsonl")
    cat, packs = catalog_from(reg, test_approve_edges=True)
    led = CoverageLedger(); taken: set = set(); cis = []
    for k in range(a.pairs):
        for dep in [d.id for d in cat.deployments]:
            cis += [c.model_dump() for c in compile_pair(cat, dep, packs, led, seed=100 + k, taken=taken, call_date=dt.date(2026, 12, 7))]
    (out / "callinfos.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False, default=str) + "\n" for c in cis))
    led.save(out / "coverage_ledger.json")
    prod_p = REPO / "registries/meta/production_aggregates_dryrun.json"
    data = MP.collect(out, a.cap_usd, cis, json.loads(prod_p.read_text()) if prod_p.exists() else None, {l: n for l, n, _ in PLAN})
    (out / "page").mkdir(exist_ok=True)
    (out / "page/index.html").write_text(MP.render(data), encoding="utf-8")
    (out / "page/data.json").write_text(json.dumps({k: v for k, v in data.items() if k != "lineage"}, ensure_ascii=False, default=str))
    print(json.dumps({"layers": {k: v["accepted"] for k, v in data["layers"].items()}, "alarms": len(data["alarms"]), "callinfos": len(cis),
                      "page": str(out / "page/index.html")}))


if __name__ == "__main__":
    main()
