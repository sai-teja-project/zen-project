"""Build an internal development-review release (trace page data + ChatGPT bundle) from canonical data.

  python scripts/build_review_release.py <release_name> <out_dir> <dataset>[:label] ...

Every trace carries explicit status tags; none is presented as a validated benchmark item:
  passed_deterministic_checks | rejected | replay_inconsistency | critic_findings:<n> | awaiting_native_review
"""
from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

from zen.checkpoints.interface import render
from zen.export.review import checkpoint_markdown, trace_markdown
from zen.generation.world import build_world
from zen.paths import DATA
from zen.schemas.checkpoint import Checkpoint
from zen.schemas.config import ScenarioConfig
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl
from zen.validation.validators import observe_complexity, validate_trace

KEEP = ("id", "type", "reference_text", "text", "raw_text", "segment", "stt_errors", "tool_name", "arguments", "result", "error",
        "phase", "duration_ms", "delivered_text", "undelivered_text", "annotations", "source_event_id", "overlaps_with")


def collect(dataset: str, label: str):
    ds = Dataset(dataset)
    cfgs = {c["config_id"]: ScenarioConfig.model_validate(c) for c in read_jsonl(ds.configs)}
    crit_f = DATA / "datasets" / dataset / "critic_reports.jsonl"
    crit = {json.loads(l)["trace_id"]: json.loads(l) for l in crit_f.read_text().splitlines() if l.strip()} if crit_f.exists() else {}
    cps = read_jsonl(ds.checkpoints, Checkpoint) if ds.checkpoints.exists() else []
    for t in read_jsonl(ds.raw, Trace):
        cfg = cfgs[t.provenance.config_id]
        w = build_world(cfg)
        r = validate_trace(t, w)
        c = crit.get(t.trace_id, {})
        tags = ["passed_deterministic_checks" if r.accepted else "rejected"]
        if any(x.code in ("consequential_field_added_by_replay", "observation_mismatch") for x in r.warnings + r.errors):
            tags.append("replay_inconsistency")
        if c.get("findings"):
            tags.append(f"critic_findings:{len(c['findings'])}")
        tags.append("awaiting_native_review")
        toks = [x for e in t.events if e.type == "stt_final" for x in (e.text or "").split()]
        yield {
            "arm": label, "dataset": dataset, "trace_id": t.trace_id, "mode": t.mode, "lang": t.language,
            "scenario": t.scenario_id.replace("AUT-ARCH-", "").replace("-", " ").title(), "terminal": t.terminal_state,
            "turns": observe_complexity(t)["customer_turns"], "observed": observe_complexity(t),
            "latin": f"{sum(1 for x in toks if re.search(r'[A-Za-z]', x) and not re.search(r'[0-9]', x))}/{len(toks)}",
            "accepted": r.accepted, "tags": tags, "codes": sorted({e.code for e in r.errors}),
            "errors": [{"code": e.code, "event_id": e.event_id, "message": e.message[:300]} for e in r.errors],
            "warnings": [{"code": e.code, "event_id": e.event_id, "message": e.message[:300]} for e in r.warnings
                         if e.code not in ("variant_name_resolved",)],
            "critic": c, "customer": {k: cfg.customer.get(k) for k in ("initial_emotion", "misconception", "needs_to_consult", "time_pressure")},
            "environment": cfg.environment, "faults": cfg.business_system, "config": cfg.model_dump(mode="json"),
            "events": [{k: v for k, v in e.model_dump(mode="json").items() if k in KEEP and v not in (None, [], {})} for e in t.events],
            "final_state": r.replay_final_state,
            "projection": [m.model_dump(exclude_defaults=True) for m in render(t.events)],
            "checkpoints": [cp for cp in cps if cp.parent_trace_id == t.trace_id],
            "_trace": t, "_report": r,
        }


def main(name: str, out: str, specs: list[str]) -> None:
    out_p = Path(out)
    out_p.mkdir(parents=True, exist_ok=True)
    rows = [x for s in specs for x in collect(*(s.split(":") + [s])[:2])]
    page = [{k: v for k, v in x.items() if not k.startswith("_") and k not in ("config", "projection", "checkpoints")}
            | {"n_checkpoints": len(x["checkpoints"])} for x in rows]
    (out_p / "page_data.json").write_text(json.dumps(page, ensure_ascii=False))
    b = out_p / f"{name}_chatgpt_bundle"
    b.mkdir(exist_ok=True)
    md, jl, proj, cpm = [], [], [], []
    for x in rows:
        st = ", ".join(x["tags"])
        crit = x["critic"]
        cmd = "".join(f"- critic {f['severity']} / {f['category']} at {', '.join(f['event_ids'])} ({f['certainty']}): {f['explanation']}\n"
                      for f in crit.get("findings", []))
        md.append(f"\n\n---\n\n## [{x['arm']}] {x['trace_id']} — {x['lang']} — {x['scenario']} — {x['mode']}\n\nStatus: **{st}**\n\n"
                  + trace_markdown(x["_trace"], x["_report"].as_dict(), x["final_state"])
                  + (f"\n**Independent reviewer** (advisory, NOT calibrated): realism {crit.get('realism', {}).get('score_1_to_5', '-')}\n" + cmd if crit else ""))
        jl.append(json.dumps({k: v for k, v in x.items() if not k.startswith("_") and k != "checkpoints"}, ensure_ascii=False, default=str))
        proj.append(json.dumps({"trace_id": x["trace_id"], "messages": x["projection"]}, ensure_ascii=False))
        cpm += [checkpoint_markdown(c) for c in x["checkpoints"]]
    head = ["| set | trace | mode | lang | scenario | outcome | status |", "|---|---|---|---|---|---|---|"]
    head += [f"| {x['arm']} | {x['trace_id']} | {x['mode']} | {x['lang']} | {x['scenario']} | {x['terminal']} | {', '.join(x['tags'])} |" for x in rows]
    (b / "traces.md").write_text(f"# {name}: internal development-review release (NOT a benchmark release)\n\n" + "\n".join(head) + "".join(md))
    (b / "traces.jsonl").write_text("\n".join(jl) + "\n")
    (b / "agent_visible_projections.jsonl").write_text("\n".join(proj) + "\n")
    (b / "checkpoints.md").write_text(f"# {name}: sub-axis test points (unaudited)\n\n" + "\n\n---\n\n".join(cpm))
    zp = out_p / f"{name}_chatgpt_bundle.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(b.rglob("*")):
            z.write(f, f.relative_to(b.parent))
    print(json.dumps({"traces": len(rows), "bundle": str(zp),
                      "status": {x["trace_id"]: x["tags"] for x in rows}}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
