"""zen — command-line interface. Every command performs a real operation; paid calls require an explicit
non-mock profile and are refused under --dry-run."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Optional

import typer

from zen.paths import DATA, REGISTRIES

app = typer.Typer(add_completion=False, no_args_is_help=True, help="Zen benchmark data engine")


def _print(obj) -> None:
    typer.echo(json.dumps(obj, indent=1, ensure_ascii=False, default=str))


@app.command("import-taxonomy")
def import_taxonomy_cmd(file: Path = typer.Option(..., exists=True), version: str = "1.0"):
    """Import zen_eval_axes.xlsx into registries/evaluation/zen_taxonomy.json (stable IDs, verbatim text)."""
    from zen.registries.taxonomy import import_taxonomy, save_taxonomy
    t = import_taxonomy(file, version)
    p = save_taxonomy(t)
    _print({"written": str(p), "axes": len(t.axes), "sub_axes": len(t.sub_axes()), "variants": len(t.variants()), "sha256": t.source_sha256})


@app.command("import-domain")
def import_domain_cmd(domain: str = "automotive", file: Path = typer.Option(..., exists=True)):
    """Import a domain catalogue (.html from the ZenVoice-Bench page, or .json/.yaml in DomainCatalog form)."""
    from zen.registries.domain import check_scenarios_against_catalog, import_catalog, save_catalog
    c = import_catalog(file, domain)
    p = save_catalog(c)
    _print({"written": str(p), "use_cases": len(c.use_cases), "scenarios": len(c.scenario_ids()), "composites": len(c.composites),
            "transitions": len(c.transitions), "call_events": len(c.call_events), "call_shapes": len(c.call_shapes),
            "scenario_definition_problems": check_scenarios_against_catalog(domain)})


@app.command()
def sample(dataset: str = typer.Option(..., help="dataset name (data/datasets/<name>)"), count: int = 10, seed: int = 42,
           mode: str = "naturalistic", language: Optional[str] = None, scenario: Optional[str] = None,
           matched: bool = typer.Option(False, help="expand each sample into a matched family across all six languages")):
    """Sample scenario configurations (no LLM calls) and append them to the dataset."""
    from zen.fixtures.pilot import LANGS
    from zen.sampling.sampler import Sampler
    from zen.storage.store import Dataset, append_jsonl
    s = Sampler(seed)
    cfgs = s.sample(count, mode=mode, language=language, scenario_id=scenario)
    if matched:
        cfgs = [m for i, c in enumerate(cfgs) for m in Sampler.matched_multilingual(c, LANGS, seed + i)]
    ds = Dataset(dataset)
    append_jsonl(ds.configs, cfgs)
    _print({"dataset": dataset, "sampled": len(cfgs), "by_scenario": _count(c.scenario_id for c in cfgs), "by_language": _count(c.language for c in cfgs)})


def _count(it) -> dict:
    d: dict = {}
    for x in it:
        d[x] = d.get(x, 0) + 1
    return d


@app.command("pilot-configs")
def pilot_configs_cmd(dataset: str = "pilot", seed: int = 2026):
    """Write the 30-call matched multilingual pilot + 4 counterfactual configs to a dataset."""
    from zen.fixtures.pilot import pilot_configs
    from zen.storage.store import Dataset, append_jsonl, read_jsonl
    ds = Dataset(dataset)
    have = {c["config_id"] for c in read_jsonl(ds.configs)}
    new = [c for c in pilot_configs(seed) if c.config_id not in have]
    append_jsonl(ds.configs, new)
    _print({"dataset": dataset, "added": len(new)})


@app.command()
def generate(dataset: str = typer.Option(...), provider: str = "mock-generator", count: Optional[int] = None,
             dry_run: bool = typer.Option(False, help="refuse any non-mock (paid) call"), concurrency: Optional[int] = None):
    """Single-pass generation: one inference per pending config (resumable)."""
    from zen import pipeline
    from zen.schemas.config import ScenarioConfig
    from zen.storage.store import Dataset, read_jsonl
    ds = Dataset(dataset)
    cfgs = read_jsonl(ds.configs, ScenarioConfig)
    if count:
        cfgs = cfgs[:count]
    _print(pipeline.generate(ds, cfgs, provider, dry_run=dry_run, concurrency=concurrency))


@app.command()
def validate(dataset: str = typer.Option(...)):
    """Deterministic validation + sandbox replay; splits traces into validated/rejected."""
    from zen import pipeline
    from zen.storage.store import Dataset
    _print(pipeline.validate(Dataset(dataset)))


@app.command("extract-checkpoints")
def extract_checkpoints_cmd(dataset: str = typer.Option(...)):
    """Extract frozen checkpoints (with applicability decisions and leakage checks)."""
    from zen import pipeline
    from zen.storage.store import Dataset
    _print(pipeline.extract_checkpoints(Dataset(dataset)))


@app.command()
def coverage(dataset: str = typer.Option(...), config: Optional[Path] = None, benchmark: Optional[str] = None,
             model: Optional[str] = None, show: int = 25):
    """Variant x language coverage (planned / generated / validated / executed) and deficits."""
    from zen.coverage.engine import compute, load_targets, write_sqlite
    from zen.schemas.checkpoint import EvaluationRecord
    from zen.storage.store import Dataset, execution_dir, read_jsonl
    ds = Dataset(dataset)
    evals = read_jsonl(execution_dir(benchmark, model) / "evaluations.jsonl", EvaluationRecord) if benchmark and model else None
    rows = compute(ds, evals, load_targets(config))
    write_sqlite(rows, ds.coverage_db)
    (ds.dir / "coverage.json").write_text(json.dumps(rows, ensure_ascii=False))
    validated = [r for r in rows if r["validated_checkpoints"]]
    _print({"rows": len(rows), "status_counts": _count(r["status"] for r in rows),
            "sub_axes_with_validated_opportunities": len({r["sub_axis_id"] for r in validated}),
            "sqlite": str(ds.coverage_db),
            "top_validated": sorted(({k: r[k] for k in ("sub_axis_id", "language", "validated_checkpoints", "unique_parent_traces", "manifestations_seen", "target", "deficit")}
                                     for r in validated), key=lambda r: -r["validated_checkpoints"])[:show]})


@app.command("generate-gaps")
def generate_gaps(dataset: str = typer.Option(...), config: Optional[Path] = None, out_dataset: Optional[str] = None,
                  seed: int = 99, max_configs: int = 30):
    """Plan diagnostic configs for the largest validated-coverage deficits (greedy). Run `generate` next."""
    from zen.coverage.engine import compute, load_targets, plan_gaps
    from zen.storage.store import Dataset, append_jsonl
    rows = compute(Dataset(dataset), None, load_targets(config))
    cfgs = plan_gaps(rows, seed=seed, max_configs=max_configs)
    target = Dataset(out_dataset or dataset)
    append_jsonl(target.configs, cfgs)
    _print({"planned_configs": len(cfgs), "dataset": target.name, "by_scenario_language": _count(f"{c.scenario_id}|{c.language}" for c in cfgs),
            "note": "planned coverage only; counts become validated after generate/validate/extract"})


@app.command()
def audit(dataset: str = typer.Option(...), provider: str = "mock-auditor", sample_rate: float = 0.1, seed: int = 5,
          dry_run: bool = False):
    """Optional independent semantic audit of a sample of validated traces (costed as stage=audit)."""
    from zen.providers.base import make_client
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, append_jsonl, read_jsonl
    from zen.validation.audit import audit as do_audit
    ds = Dataset(dataset)
    res = asyncio.run(do_audit(read_jsonl(ds.validated, Trace), make_client(provider, ledger_path=ds.ledger, dry_run=dry_run),
                               sample_rate=sample_rate, seed=seed))
    append_jsonl(ds.p("audits.jsonl"), res)
    _print({"audited": len(res), "verdicts": _count(r.get("verdict") for r in res)})


@app.command()
def freeze(dataset: str = typer.Option(...), version: str = typer.Option(...), allow_provisional: bool = False,
           allow_unqualified: bool = False):
    """Freeze checkpoints into an immutable benchmark version with family-level splits."""
    from zen.storage.freeze import freeze as do_freeze
    from zen.storage.store import Dataset
    _print(do_freeze(Dataset(dataset), version, allow_provisional=allow_provisional, allow_unqualified=allow_unqualified))


@app.command()
def evaluate(benchmark: str = typer.Option(...), model: str = typer.Option(..., help="candidate provider profile"),
             judge: str = "mock-judge", split: Optional[str] = None, label: Optional[str] = None, dry_run: bool = False,
             limit: Optional[int] = None):
    """Run a candidate on frozen checkpoints and evaluate applicable variants."""
    from zen.evaluation.evaluator import evaluate as ev
    from zen.execution.runner import run_many
    from zen.providers.base import make_client
    from zen.storage.freeze import load_benchmark
    from zen.storage.store import execution_dir, write_jsonl
    cps = load_benchmark(benchmark, split)[:limit] if limit else load_benchmark(benchmark, split)
    label = label or model
    out = execution_dir(benchmark, label)
    ledger = out / "ledger.jsonl"
    cand = make_client(model, ledger_path=ledger, dry_run=dry_run, cache=False)
    jud = make_client(judge, ledger_path=ledger, dry_run=dry_run) if judge else None

    async def go():
        recs = await run_many(cps, cand, benchmark_version=benchmark, candidate_label=label)
        evs = await asyncio.gather(*(ev(cp, r, jud) for cp, r in zip(cps, recs)))
        return recs, evs

    recs, evs = asyncio.run(go())
    write_jsonl(out / "executions.jsonl", recs)
    write_jsonl(out / "evaluations.jsonl", evs)
    verdicts = _count(r.verdict for e in evs for r in e.results)
    _print({"benchmark": benchmark, "candidate": label, "checkpoints": len(cps), "execution_errors": sum(1 for r in recs if r.error),
            "verdicts": verdicts, "output": str(out)})


@app.command()
def report(benchmark: str = typer.Option(...), model: str = typer.Option(...), output: Path = Path("report.json"),
           dataset: Optional[str] = None):
    """Hierarchical benchmark report for one candidate (JSON)."""
    from zen.coverage.engine import compute
    from zen.reporting.report import build_report
    from zen.schemas.checkpoint import EvaluationRecord
    from zen.storage.freeze import load_benchmark
    from zen.storage.store import Dataset, execution_dir, read_jsonl
    evals = read_jsonl(execution_dir(benchmark, model) / "evaluations.jsonl", EvaluationRecord)
    strategies = {c.checkpoint_id: c.strategy for c in load_benchmark(benchmark)}
    cov = compute(Dataset(dataset), evals) if dataset else None
    rep = build_report(evals, coverage_rows=cov, strategies=strategies, meta={"benchmark": benchmark, "candidate": model,
                                                                             "costs": _costs(benchmark, model)})
    output.write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    _print({"written": str(output), "overall_macro": rep["overall"]["overall_macro"],
            "per_language": {l: v["overall_macro"] for l, v in rep["per_language"].items()},
            "critical": {k: rep["critical_policy_and_security"][k] for k in ("critical_observations", "critical_failures", "critical_violation_rate")},
            "provisional_observations": rep["meta"]["provisional_observations"]})


@app.command()
def compare(benchmark: str = typer.Option(...), models: str = typer.Option(..., help="comma-separated labels"),
            output: Optional[Path] = None):
    """Paired comparison of candidates on identical checkpoints (cluster bootstrap by family)."""
    from zen.reporting.report import compare as cmp
    from zen.schemas.checkpoint import EvaluationRecord
    from zen.storage.store import execution_dir, read_jsonl
    per = {m: read_jsonl(execution_dir(benchmark, m) / "evaluations.jsonl", EvaluationRecord) for m in models.split(",")}
    res = cmp(per)
    if output:
        output.write_text(json.dumps(res, indent=1))
    _print(res)


def _costs(benchmark: str, model: str) -> dict:
    from zen.providers.base import Ledger
    from zen.storage.store import execution_dir
    return Ledger(execution_dir(benchmark, model) / "ledger.jsonl").summary()


@app.command()
def costs(dataset: Optional[str] = None, benchmark: Optional[str] = None, model: Optional[str] = None):
    """Cost and API-invocation accounting, kept separate per stage (generation / audit / candidate / judge)."""
    from zen.providers.base import Ledger
    from zen.storage.store import Dataset, read_jsonl
    out: dict = {}
    if dataset:
        ds = Dataset(dataset)
        gen = Ledger(ds.ledger).summary()
        acc = len(read_jsonl(ds.validated))
        cps = len(read_jsonl(ds.checkpoints))
        total = sum(s["cost_usd"] for s in gen.values())
        out["generation"] = {"by_stage": gen, "generated_traces": len(read_jsonl(ds.raw)), "accepted_traces": acc, "checkpoints": cps,
                             "cost_per_accepted_trace": round(total / acc, 6) if acc else None,
                             "cost_per_checkpoint": round(total / cps, 6) if cps else None}
    if benchmark and model:
        out["execution"] = _costs(benchmark, model)
    _print(out)


@app.command("export-harness")
def export_harness(benchmark: str = typer.Option(...), output: Path = Path("harness_turns.jsonl"), split: Optional[str] = None):
    """Export candidate-visible checkpoint payloads in the Zen Harness turn format."""
    from zen.export.harness import to_harness
    from zen.storage.freeze import load_benchmark
    from zen.storage.store import write_jsonl
    n = write_jsonl(output, [to_harness(c) for c in load_benchmark(benchmark, split)])
    _print({"written": str(output), "checkpoints": n})


@app.command("review-export")
def review_export(dataset: str = typer.Option(...), benchmark: Optional[str] = None, model: Optional[str] = None,
                  output: Optional[Path] = None):
    """Write human-review Markdown (traces + one file per checkpoint) from the canonical JSON."""
    from zen.export.review import checkpoint_markdown, trace_markdown
    from zen.schemas.checkpoint import Checkpoint, EvaluationRecord, ExecutionRecord
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, execution_dir, read_jsonl
    ds = Dataset(dataset)
    out = output or ds.dir / "review"
    (out / "checkpoints").mkdir(parents=True, exist_ok=True)
    traces = read_jsonl(ds.validated, Trace)
    (out / "traces.md").write_text("\n".join(trace_markdown(t) for t in traces), encoding="utf-8")
    cps = read_jsonl(ds.checkpoints, Checkpoint)
    recs = evs = {}
    if benchmark and model:
        d = execution_dir(benchmark, model)
        recs = {r.checkpoint_id: r for r in read_jsonl(d / "executions.jsonl", ExecutionRecord)}
        evs = {e.checkpoint_id: e for e in read_jsonl(d / "evaluations.jsonl", EvaluationRecord)}
    by_id = {c.checkpoint_id: c for c in cps}
    twins = {c.twin_of: c for c in cps if c.twin_of}
    for c in cps:
        (out / "checkpoints" / f"{c.checkpoint_id}.md").write_text(
            checkpoint_markdown(c, recs.get(c.checkpoint_id), evs.get(c.checkpoint_id), twins.get(c.checkpoint_id) or by_id.get(c.twin_of or "")),
            encoding="utf-8")
    _print({"traces": len(traces), "checkpoints": len(cps), "written": str(out)})


@app.command("prompt-preview")
def prompt_preview(dataset: str = typer.Option(...), index: int = 0, output: Path = Path("prompt_preview.md")):
    """Write the exact generation prompt for one config (to inspect before any paid run)."""
    from zen.generation.generator import write_prompt_preview
    from zen.schemas.config import ScenarioConfig
    from zen.storage.store import Dataset, read_jsonl
    cfg = read_jsonl(Dataset(dataset).configs, ScenarioConfig)[index]
    _print({"written": str(write_prompt_preview(cfg, output)), "chars": output.stat().st_size})


# ---------------------------------------------------------------- reviewer feedback (failure classes)
FEEDBACK = Path(__file__).resolve().parents[2] / "data" / "feedback" / "issues.jsonl"


DIMENSIONS = ("linguistic_naturalness", "colloquial_authenticity", "code_mixing", "customer_realism", "agent_realism",
              "interaction_progression", "business_correctness", "stt_plausibility", "evaluation_validity")


@app.command("feedback-add")
def feedback_add(trace_id: str = typer.Option(...), explanation: str = typer.Option(..., help="reason: what is wrong (or right) and why"),
                 category: str = typer.Option(..., help="failure class id from registries/feedback/failure_classes.yaml, FC-NEW, or POSITIVE"),
                 dimension: str = typer.Option(..., help="|".join(DIMENSIONS)),
                 event: str = typer.Option("", help="event id(s), comma-separated"), language: str = typer.Option("", help="hi-IN, ta-IN, ..."),
                 excerpt: str = typer.Option("", help="exact problematic (or exemplary) text"),
                 suggestion: str = typer.Option("", help="suggested correction or a valid alternative expression"),
                 severity: str = typer.Option("major", help="critical|major|minor|uncertain|positive"),
                 affects_validity: bool = typer.Option(False, help="does it invalidate benchmark evidence (trace or test point)?"),
                 realism_only: bool = typer.Option(False, help="affects realism/naturalness only, not correctness"),
                 root_cause: str = typer.Option("", help="suspected cause: prompt|sampling|knowledge|validator|sandbox|stt|exporter|other"),
                 reviewer: str = typer.Option("team"), native_speaker: bool = typer.Option(False),
                 source: str = typer.Option("human", help="human|critic")):
    """Record one reviewer finding or positive example (append-only). Preferences are NOT turned into hard rules
    automatically: findings are grouped by failure class and fixed at the class level after adjudication."""
    import datetime as _dt
    import uuid as _uuid
    import yaml as _y
    classes = _y.safe_load((Path(__file__).resolve().parents[2] / "registries" / "feedback" / "failure_classes.yaml").read_text())["classes"]
    if category not in classes and category not in ("FC-NEW", "POSITIVE"):
        raise typer.BadParameter(f"unknown failure class {category}; use FC-NEW to propose one or POSITIVE for good examples")
    if dimension not in DIMENSIONS:
        raise typer.BadParameter(f"dimension must be one of {DIMENSIONS}")
    FEEDBACK.parent.mkdir(parents=True, exist_ok=True)
    row = {"id": "FB-" + _uuid.uuid4().hex[:8], "trace_id": trace_id, "event": event, "language": language, "content": excerpt,
           "suggestion": suggestion, "explanation": explanation, "category": category, "dimension": dimension,
           "severity": "positive" if category == "POSITIVE" else severity, "affects_validity": affects_validity,
           "realism_only": realism_only, "root_cause": root_cause, "reviewer": reviewer, "native_speaker": native_speaker,
           "source": source, "status": "open", "recorded_at": _dt.datetime.now().isoformat(timespec="seconds")}
    with FEEDBACK.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    _print({"recorded": row})


@app.command("feedback-adjudicate")
def feedback_adjudicate(ids: str = typer.Option(..., help="comma-separated feedback ids that conflict or need a decision"),
                        decision: str = typer.Option(..., help="accepted|rejected|split|needs_native_review"),
                        rationale: str = typer.Option(...), action: str = typer.Option("", help="what changes: validator|knowledge|prompt|sampling|test|none"),
                        adjudicator: str = typer.Option("team-lead")):
    """Record an adjudication over one or more findings (append-only; the latest decision per id wins)."""
    import datetime as _dt
    row = {"adjudication": True, "ids": [x.strip() for x in ids.split(",")], "decision": decision, "rationale": rationale,
           "action": action, "adjudicator": adjudicator, "recorded_at": _dt.datetime.now().isoformat(timespec="seconds")}
    FEEDBACK.parent.mkdir(parents=True, exist_ok=True)
    with FEEDBACK.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    _print({"recorded": row})


@app.command("feedback-summary")
def feedback_summary():
    """Findings grouped by failure class and source (human vs critic), with the class status."""
    import collections as _c
    import yaml as _y
    classes = _y.safe_load((Path(__file__).resolve().parents[2] / "registries" / "feedback" / "failure_classes.yaml").read_text())["classes"]
    allrows = [json.loads(l) for l in FEEDBACK.read_text(encoding="utf-8").splitlines() if l.strip()] if FEEDBACK.exists() else []
    decided = {i: a["decision"] for a in allrows if a.get("adjudication") for i in a["ids"]}
    rows = [r for r in allrows if not r.get("adjudication")]
    for r in rows:
        r["source"] = r.get("source", "human")
        r["severity"] = r.get("severity", "uncertain")
        r["decision"] = decided.get(r.get("id"), "pending")
    out = {}
    for cls, grp in sorted(_c.defaultdict(list, {k: [r for r in rows if r["category"] == k] for k in {r["category"] for r in rows}}).items()):
        out[cls] = {"status": classes.get(cls, {}).get("status", "proposed"), "count": len(grp),
                    "by_source": dict(_c.Counter(r["source"] for r in grp)), "by_severity": dict(_c.Counter(r["severity"] for r in grp)),
                    "decisions": dict(_c.Counter(r["decision"] for r in grp)),
                    "affects_validity": sum(bool(r.get("affects_validity")) for r in grp),
                    "dimensions": dict(_c.Counter(r.get("dimension", "-") for r in grp)),
                    "traces": sorted({r["trace_id"] for r in grp})}
    _print(out)


domain_app = typer.Typer(help="Domain understanding and grounding of supplied business designs")
app.add_typer(domain_app, name="domain")


@domain_app.command("ground")
def domain_ground(composition: str, domain: str = "automotive", profile: str = "litellm-sonnet") -> None:
    """Ground one supplied composition into an executable archetype (one bounded model call; ledgered)."""
    import asyncio
    from zen.domain import grounding as G
    from zen.registries.domain import domain_dir
    led = domain_dir(domain) / "grounded" / "ledger.jsonl"
    print(json.dumps(asyncio.run(G.ground(domain, composition, profile, ledger_path=led)), indent=1, default=str, ensure_ascii=False))


@domain_app.command("matrix")
def domain_matrix(domain: str = "automotive") -> None:
    """Registry-level implementation matrix (imported vs executable scenarios, compositions, transitions)."""
    from zen.domain import matrix
    p = matrix.write(domain); s = matrix.build(domain)["summary"]; matrix.assumptions(domain)
    print(json.dumps({k: s[k] for k in ("scenarios", "compositions", "transitions")}, indent=1)); print(p)


engine_app = typer.Typer(help="Autonomous dataset engine (spec-driven; no Claude Code at runtime)")
app.add_typer(engine_app, name="engine")


@engine_app.command("validate-spec")
def engine_validate_spec(spec: str) -> None:
    from zen.engine.spec import load_spec, validate_spec
    probs = validate_spec(load_spec(spec)); typer.echo(json.dumps({"ok": not probs, "problems": probs}, indent=1))


@engine_app.command("plan")
def engine_plan(spec: str) -> None:
    """Feasibility + first-round allocation (no generation)."""
    import random
    from zen.engine.feasibility import feasibility
    from zen.engine.ledger import RunLedger
    from zen.engine.planner import plan_round
    from zen.engine.spec import load_spec
    import tempfile
    from pathlib import Path
    s = load_spec(spec)
    typer.echo(json.dumps({"feasibility": feasibility(s), "first_round": plan_round(s, RunLedger(Path(tempfile.mkdtemp()) / "l.json"), s.round_size, random.Random(s.seed))}, ensure_ascii=False, indent=1))


@engine_app.command("run")
def engine_run(spec: str, name: Optional[str] = None, max_rounds: Optional[int] = None) -> None:
    """Run (or resume) a dataset build end to end."""
    from zen.engine.runner import run
    from zen.engine.spec import load_spec
    typer.echo(json.dumps(run(load_spec(spec), name, max_rounds), ensure_ascii=False, indent=1, default=str))


@engine_app.command("compare-freeze")
def engine_compare_freeze(spec: str) -> None:
    """Sample and freeze the config set for an author/reviewer comparison (no model calls)."""
    from zen.engine import compare as C
    print(json.dumps({k: v for k, v in C.freeze(C.load(spec)).items() if k != "spec"}, indent=1))


@engine_app.command("compare-run")
def engine_compare_run(spec: str) -> None:
    """Run the author x reviewer comparison on the frozen configs (paid; budget-capped by the spec)."""
    from zen.engine import compare as C
    print(json.dumps(C.run(C.load(spec)), indent=1, default=str))


@engine_app.command("compare-report")
def engine_compare_report(spec: str) -> None:
    """Recompute the comparison report from stored artefacts (no model calls)."""
    from zen.engine import compare as C
    print(json.dumps(C.report(C.load(spec)), indent=1, default=str))


@engine_app.command("revalidate")
def engine_revalidate(spec: str, name: Optional[str] = None) -> None:
    """Re-verify an existing run's opportunities through the mutation gate (paid: mutant generation + judge + repair)."""
    from zen.engine.runner import revalidate
    from zen.engine.spec import load_spec
    print(json.dumps(revalidate(load_spec(spec), name), indent=1, default=str))


@engine_app.command("status")
def engine_status(name: str) -> None:
    from zen.engine.ledger import RunLedger
    from zen.engine.runner import RUNS
    led = RunLedger(RUNS / name / "ledger.json")
    typer.echo(json.dumps({"status": led.d.get("status"), "rounds": led.d.get("rounds"), "accepted": len(led.d["accepted"]),
                           "attempts": len(led.d["attempts"]), "inflight": led.d["inflight"], "tokens": led.d.get("tokens"),
                           "evaluation": led.evaluation()["parents_per_sub_axis"], "remaining": led.d.get("remaining_deficits")}, indent=1))


@engine_app.command("export")
def engine_export(spec: str, name: Optional[str] = None) -> None:
    from zen.engine.export import export
    from zen.engine.spec import load_spec
    s = load_spec(spec); typer.echo(json.dumps(export(s, name or s.name)))


@app.command("run-batch")
def run_batch_cmd(experiment: str = typer.Option(...), batch: int = typer.Option(...), author: str = typer.Option(...),
                  reviewer: str = typer.Option(...), budget_tokens: int = typer.Option(...), concurrency: int = 8) -> None:
    """Run one batch end to end (author with sandbox, validate, retry, targets, logic review, discovery, report)."""
    from zen.orchestrator import run_batch
    typer.echo(run_batch(experiment, batch, author, reviewer, budget_tokens, concurrency))


@app.command("approve-batch")
def approve_batch_cmd(experiment: str = typer.Option(...), batch: int = typer.Option(...), reviewer: str = typer.Option(...),
                      note: str = "") -> None:
    """Record human approval of a reviewed batch; the next batch refuses to start without it."""
    from zen.orchestrator import approve
    approve(experiment, batch, reviewer, note)
    typer.echo("approved")


@app.command("normalize-configs")
def normalize_configs(source: str = typer.Option(...), target: str = typer.Option(...)) -> None:
    """Copy a dataset's configs into another dataset with current sampling principles applied (originals untouched)."""
    from zen.sampling.normalize import normalize
    from zen.schemas.config import ScenarioConfig
    from zen.storage.store import Dataset, append_jsonl, read_jsonl
    out, rep = [], []
    for c in read_jsonl(Dataset(source).configs):
        n, r = normalize(c)
        out.append(ScenarioConfig.model_validate({k: v for k, v in n.items() if k != "normalized_from"})); rep.append(r)
    append_jsonl(Dataset(target).configs, out)
    (Dataset(target).dir / "normalisation_report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    typer.echo(json.dumps({"normalised": len(out), "target": target}))


@app.command("sandbox-call")
def sandbox_call(dataset: str = typer.Option(...), config: str = typer.Option(...), tool: str = typer.Option(...),
                 args: str = typer.Option("{}", help="JSON object of tool arguments")) -> None:
    """Execute one tool call in the deterministic sandbox during authoring; prints the authoritative observation."""
    from zen.environment.session import call
    typer.echo(json.dumps(call(dataset, config, tool, json.loads(args)), ensure_ascii=False, indent=1))


@app.command("colloquial")
def colloquial(language: str = typer.Option(..., help="hi-IN, ta-IN, te-IN, kn-IN, ml-IN, mr-IN (also gu-IN, bn-IN)"),
               scenario: str = typer.Option("", help="scenario id to condition on, e.g. AUT-ARCH-ESTIMATE"),
               function: str = typer.Option("", help="communicative function filter, e.g. closing, money_amount, confirm_verify"),
               k: int = typer.Option(8), seed: int = typer.Option(0), query: str = typer.Option("", help="substring in the formal phrase or meaning")):
    """Retrieve native-annotator register corrections (formal agent phrase -> what people say). Same retrieval the
    generator uses; provider-independent (registries/linguistic/colloquial_register.jsonl)."""
    from zen.linguistics.colloquial import load, retrieve
    from zen.generation.generator import REGISTER_RESOURCE
    entries = load(REGISTER_RESOURCE)
    if function:
        entries = [e for e in entries if function in e.functions]
    if query:
        entries = [e for e in entries if query.lower() in (e.formal_phrase + " " + e.meaning).lower()]
    picked = retrieve(entries, language=language, scenario_id=scenario or "AUT-ARCH-ESTIMATE", k=k, seed=seed)
    _print([{"id": e.entry_id, "formal": e.formal_phrase, "people_say": e.colloquial, "code_mixed": e.code_mixed,
             "why": e.reason_category, "functions": e.functions, "domain": e.source_domain, "confidence": e.confidence,
             "issues": e.issues} for e in picked])


@app.command("colloquial-skills")
def colloquial_skills(language: str = typer.Option(...), full: bool = typer.Option(False, help="include evidence rows and limits")):
    """Evidence-verified spoken-language skills for AGENT speech (registries/linguistic/skills/<lang>.yaml)."""
    from zen.linguistics.skills import load_skills, render
    if not full:
        typer.echo(render(language, max_skills=50))
        return
    _print(load_skills(language))


if __name__ == "__main__":
    app()


@app.command("view")
def view_cmd(run_dir: Path = typer.Argument(...), out: Path = typer.Argument(None, help="with --snapshot: the output .html"),
             port: int = typer.Option(8787), host: str = typer.Option("127.0.0.1", help="loopback only; anything else is refused"),
             snapshot: bool = typer.Option(False, "--snapshot", help="write one self-contained HTML file with the events embedded"),
             compare: list[Path] = typer.Option([], "--compare", help="other run dirs to load for Compare mode"),
             bundle_link: str = typer.Option(None, "--bundle-link", help="with --snapshot: relative path of a published diagnostic_bundle.json to link")):
    """live-view/1: local viewer of <run_dir>/live/events.jsonl (FastAPI + SSE, 127.0.0.1 only), or a static snapshot."""
    from zen.live import server
    if snapshot:
        if out is None:
            raise typer.BadParameter("--snapshot needs an output path: zen view --snapshot <run_dir> <out.html>")
        typer.echo(str(server.snapshot(run_dir, out, compare, bundle_link))); return
    server.check_loopback(host)
    typer.echo(f"live-view: http://{host}:{port}/  (remote: ssh -L {port}:localhost:{port} <vm>)")
    server.serve(run_dir, host=host, port=port, compare=compare)


@app.command("watch")
def watch_cmd(run_dir: Path = typer.Argument(...)):
    """live-view/1: terminal dashboard over <run_dir>/live/events.jsonl."""
    from zen.live import watch
    watch.run(run_dir)


@app.command("live-replay")
def live_replay_cmd(run_dir: Path = typer.Argument(...)):
    """live-view/1: convert an existing run directory to <run_dir>/live/events.jsonl (missing fields: "not recorded")."""
    from zen.live.replay import convert
    typer.echo(str(convert(run_dir)))


@app.command("diagnose")
def diagnose_cmd(run_dir: Path = typer.Argument(...)):
    """live-view/2: build <run_dir>/live/diagnostic_bundle.json (every panel's data; code only, no model calls)."""
    from zen.live.diagnostics import build
    b = build(run_dir)
    typer.echo(json.dumps({"bundle": str(Path(run_dir).expanduser() / "live/diagnostic_bundle.json"), "calls": len(b["calls"]),
                           "invariants": {i["id"]: i["ok"] for i in b["invariants"]}, "not_recorded": b["not_recorded"]}, indent=1))
