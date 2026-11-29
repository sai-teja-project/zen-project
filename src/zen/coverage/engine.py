"""Coverage at sub-axis level (variants are not coverage units).

Tracks, per sub-axis x language: planned, proposed, validated applicable, unique parent traces / families
(clustered independent units), executed and verdicts, plus manifestation diversity (which variant kinds of
the sub-axis have been seen) as a descriptive diversity signal.
"""
from __future__ import annotations

import sqlite3
from collections import defaultdict
from pathlib import Path
from typing import Any

import yaml

from zen.paths import CONFIGS
from zen.registries.domain import load_scenarios
from zen.registries.taxonomy import load_taxonomy
from zen.sampling.sampler import Sampler
from zen.schemas.checkpoint import Checkpoint, EvaluationRecord
from zen.schemas.config import ScenarioConfig
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl


def load_targets(path: Path | None = None) -> dict[str, Any]:
    return yaml.safe_load((path or CONFIGS / "coverage" / "pilot.yaml").read_text())


def target_for(sid: str, cfg: dict[str, Any]) -> int:
    sa = load_taxonomy().sub_axis(sid)
    if not sa.scorable:
        return 0
    t = max(cfg["defaults"]["min_per_sub_axis_per_language"], cfg.get("by_sub_axis", {}).get(sid, 0))
    return max(t, cfg.get("by_criticality", {}).get(sa.rubric.criticality, 0))


def _sub(i: str) -> str:
    return ".".join(i.split(".")[:2])


def compute(ds: Dataset, evaluations: list[EvaluationRecord] | None = None, targets: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    targets = targets or load_targets()
    tax = load_taxonomy()
    scs = load_scenarios("automotive")
    row = lambda: {"planned": 0, "proposed": 0, "validated": 0, "traces": set(), "families": set(), "scenarios": set(),
                   "naturalistic": 0, "diagnostic": 0, "manifestations": set(), "rejected": 0, "unsupported": 0,
                   "executed": 0, "PASS": 0, "FAIL": 0, "BLOCKED": 0, "INVALID_TEST": 0, "NOT_OBSERVABLE": 0}
    agg: dict[tuple[str, str], dict[str, Any]] = defaultdict(row)
    for c in read_jsonl(ds.configs, ScenarioConfig):
        for sid in {_sub(h) for h in scs[c.scenario_id].opportunity_hints} | {_sub(v) for v in c.target_variants}:
            agg[(sid, c.language)]["planned"] += 1
    for t in read_jsonl(ds.raw, Trace):
        for o in t.opportunities:
            for sid in o.sub_axis_ids:
                agg[(sid, t.language)]["proposed"] += 1
    for cp in read_jsonl(ds.checkpoints, Checkpoint):
        if cp.twin_of:
            continue  # counterfactual twins are diagnostic controls, not extra independent opportunities
        for sid in cp.hidden.applicable_sub_axis_ids:
            r = agg[(sid, cp.language)]
            r["validated"] += 1
            r["traces"].add(cp.parent_trace_id)
            r["families"].add(cp.family_id)
            r["scenarios"].add(cp.scenario_id)
            r[cp.mode] += 1
            r["manifestations"] |= set(cp.hidden.manifestations.get(sid, []))
        for sid, why in cp.hidden.rejected_sub_axis_ids.items():
            agg[(sid, cp.language)]["unsupported" if why.startswith("UNSUPPORTED") else "rejected"] += 1
    for ev in evaluations or []:
        for res in ev.results:
            r = agg[(res.sub_axis_id, ev.language)]
            r["executed"] += 1
            r[res.verdict] = r.get(res.verdict, 0) + 1
    unit = targets.get("target_unit", "unique_parent_trace")
    min_div = targets.get("diversity", {}).get("min_distinct_manifestations", 0)
    out = []
    for sa in tax.sub_axes():
        for lang in targets["languages"]:
            r = agg.get((sa.id, lang)) or row()
            units = {"unique_parent_trace": len(r["traces"]), "unique_family": len(r["families"]), "checkpoint": r["validated"]}[unit]
            tgt = target_for(sa.id, targets)
            status = ("unsupported" if sa.unsupported else "unscored" if not sa.scorable else
                      "covered" if units >= tgt else "deficit")
            out.append({"sub_axis_id": sa.id, "axis_id": sa.axis_id, "sub_axis": sa.name.strip(), "language": lang,
                        "planned": r["planned"], "proposed": r["proposed"], "validated_checkpoints": r["validated"],
                        "unique_parent_traces": len(r["traces"]), "unique_families": len(r["families"]),
                        "unique_scenarios": len(r["scenarios"]), "naturalistic": r["naturalistic"], "diagnostic": r["diagnostic"],
                        "manifestations_seen": sorted(r["manifestations"]),
                        "diversity_gap": max(0, min_div - len(r["manifestations"])) if sa.scorable else 0,
                        "rejected_proposals": r["rejected"], "unsupported": r["unsupported"], "executed": r["executed"],
                        "pass": r["PASS"], "fail": r["FAIL"], "blocked": r["BLOCKED"], "invalid": r["INVALID_TEST"],
                        "not_observable": r["NOT_OBSERVABLE"], "target": tgt, "target_unit": unit,
                        "deficit": max(0, tgt - units), "status": status})
    return out


def write_sqlite(rows: list[dict[str, Any]], path: Path) -> Path:
    if path.exists():
        path.unlink()
    con = sqlite3.connect(path)
    cols = list(rows[0])
    con.execute(f"CREATE TABLE coverage ({', '.join(c + (' INTEGER' if isinstance(rows[0][c], int) else ' TEXT') for c in cols)})")
    con.executemany(f"INSERT INTO coverage VALUES ({','.join('?' * len(cols))})",
                    [tuple(str(r[c]) if isinstance(r[c], list) else r[c] for c in cols) for r in rows])
    con.commit()
    con.close()
    return path


def plan_gaps(rows: list[dict[str, Any]], *, seed: int, max_configs: int, domain: str = "automotive") -> list[ScenarioConfig]:
    """Greedy with diminishing returns over (scenario, language). A scenario is eligible for a sub-axis only if
    its registry hints name that sub-axis. Each config targets the deficit sub-axes plus under-seen manifestations
    (variant kinds) of them, as generation guidance for diversity."""
    tax = load_taxonomy()
    scs = load_scenarios(domain)
    deficit = {(r["sub_axis_id"], r["language"]): r["deficit"] for r in rows if r["status"] == "deficit"}
    seen = {(r["sub_axis_id"], r["language"]): set(r["manifestations_seen"]) for r in rows}
    sampler = Sampler(seed)
    planned: dict[tuple[str, str], int] = defaultdict(int)
    out: list[ScenarioConfig] = []
    while deficit and len(out) < max_configs:
        best, best_score, best_subs = None, 0.0, []
        for sid, sd in scs.items():
            if sid not in sampler.cfg["scenarios"]:
                continue
            hinted = {_sub(h) for h in sd.opportunity_hints}
            for lang in {l for _, l in deficit}:
                subs = sorted(s for s in hinted if deficit.get((s, lang), 0) > 0)
                score = len(subs) / (1 + planned[(sid, lang)])
                if score > best_score:
                    best, best_score, best_subs = (sid, lang), score, subs
        if not best:
            break
        sid, lang = best
        planned[best] += 1
        manif = []
        for s in best_subs:  # least-seen manifestations of each target sub-axis, as diversity guidance
            unseen = [v.id for v in tax.sub_axis(s).variants if v.id not in seen.get((s, lang), set())]
            manif += unseen[:2]
        out.append(sampler.sample_one(scenario_id=sid, language=lang, mode="diagnostic", target_variants=best_subs + manif))
        for s in best_subs:
            deficit[(s, lang)] -= 1
            if deficit[(s, lang)] <= 0:
                del deficit[(s, lang)]
    return out
