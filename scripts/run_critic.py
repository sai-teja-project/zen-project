"""Semantic critic over a dataset via the file handoff (independent reviewer: a fresh subagent per trace).

  python scripts/run_critic.py render  <dataset>   # writes data/handoff/critic-subagent/<trace_id>.prompt.md
  python scripts/run_critic.py collect <dataset>   # parses responses -> data/datasets/<d>/critic_reports.jsonl
                                                   # and records findings as feedback (source=critic)
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

from zen.generation.world import build_world
from zen.paths import DATA
from zen.schemas.config import ScenarioConfig
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl
from zen.validation.critic import CRITIC_VERSION, build_prompt, parse

HANDOFF = DATA / "handoff" / "critic-subagent"
FEEDBACK = DATA / "feedback" / "issues.jsonl"
# critic category -> failure class (feedback registry); unmapped categories go to FC-NEW for triage
CLASS = {"agent_knowledge_leak": "FC-AGENT-HIDDEN-STATE", "customer_knowledge_leak": "FC-CUSTOMER-BOUNDARY",
         "authorization": "FC-AUTHORIZATION", "constraint_violation": "FC-TEMPORAL-CONSTRAINT",
         "outcome_mislabel": "FC-OUTCOME-LABEL", "implausible_stt_error": "FC-STT-IMPLAUSIBLE"}


def _traces(d: str):
    ds = Dataset(d)
    cfgs = {c["config_id"]: ScenarioConfig.model_validate(c) for c in read_jsonl(ds.configs)}
    reps = {json.loads(l)["trace_id"]: json.loads(l) for l in (DATA / "datasets" / d / "validation_reports.jsonl").read_text().splitlines() if l.strip()}
    for t in read_jsonl(ds.raw, Trace):
        yield t, build_world(cfgs[t.provenance.config_id]), reps.get(t.trace_id, {})


def render(d: str) -> None:
    HANDOFF.mkdir(parents=True, exist_ok=True)
    for t, w, rep in _traces(d):
        (HANDOFF / f"{t.trace_id}.prompt.md").write_text("# SYSTEM\nIndependent reviewer. Output only JSON.\n\n# USER\n"
                                                          + build_prompt(t, w, rep), encoding="utf-8")
        print(t.trace_id, t.language, t.scenario_id)


def collect(d: str) -> None:
    out, rows = [], []
    for t, _, _ in _traces(d):
        f = HANDOFF / f"{t.trace_id}.response.json"
        if not f.exists():
            print("missing", t.trace_id)
            continue
        rep = parse(f.read_text(encoding="utf-8"), t.trace_id, "critic-subagent (sonnet)")
        out.append(rep.model_dump())
        for x in rep.findings:
            rows.append({"trace_id": t.trace_id, "event": ",".join(x.event_ids), "content": x.evidence, "explanation": x.explanation,
                         "category": CLASS.get(x.category, "FC-NEW"), "critic_category": x.category, "severity": x.severity,
                         "certainty": x.certainty, "invalidates": x.invalidates, "expected": x.prevention, "constraint": "",
                         "reviewer": "critic-subagent", "source": "critic", "critic_version": CRITIC_VERSION,
                         "recorded_at": dt.datetime.now().isoformat(timespec="seconds")})
    (DATA / "datasets" / d / "critic_reports.jsonl").write_text("\n".join(json.dumps(o, ensure_ascii=False) for o in out) + "\n")
    FEEDBACK.parent.mkdir(parents=True, exist_ok=True)
    with FEEDBACK.open("a", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(out)} reports, {len(rows)} findings recorded")


if __name__ == "__main__":
    {"render": render, "collect": collect}[sys.argv[1]](sys.argv[2])
