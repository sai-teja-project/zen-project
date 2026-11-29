"""Independent-review bundle for an engine run (upload-ready ZIP, e.g. for ChatGPT or a human reviewer).
Per accepted trace: deployer system prompt, tool schemas, business policies, call date/time context, initial world
state, AUTHORITATIVE final state rebuilt by replaying the signed sandbox log, the actual state diff, execution receipts
(tool, arguments, observation, committed flag, state hash), generation model + inference mode, semantic review,
intended targets, verified opportunities and exported checkpoints. Usage: python scripts/review_bundle.py <run>"""
import json, sys, zipfile
from pathlib import Path
from zen.environment import session as S
from zen.environment.sandbox import _diff
from zen.generation.world import build_world
from zen.registries.domain import load_tools
from zen.schemas.config import ScenarioConfig
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl

name = sys.argv[1]; R = Path("data/runs") / name; ds = Dataset(name)
led = json.load(open(R / "ledger.json")); acc = {a["trace_id"]: a for a in led["accepted"]}
cfgs = {c.config_id: c for c in read_jsonl(ds.configs, ScenarioConfig)}
disc = {x["trace_id"]: x for f in sorted(x for x in R.glob("discovery_r*.json") if not x.name.endswith(".pre_mutation.json")) for x in json.load(open(f))}
logic = {x.get("trace_id"): x for f in sorted(R.glob("logic_r*.json")) for x in json.load(open(f))}
atts = {a.get("trace_id"): a for a in read_jsonl(ds.attempts) if a.get("trace_id")}
hidden = [json.loads(l) for l in open(R / "export" / "checkpoints_hidden.jsonl") if l.strip()]
cand = {json.loads(l)["checkpoint_id"]: json.loads(l) for l in open(R / "export" / "checkpoints_candidate.jsonl") if l.strip()}
tools = load_tools("automotive")
out = R / "export" / "review_bundle"; out.mkdir(exist_ok=True)
index = []
for t in read_jsonl(ds.raw, Trace):
    if t.trace_id not in acc:
        continue
    c = cfgs[t.provenance.config_id]; w = build_world(c)
    entries, integrity = S.read_log(name, c.config_id)
    sb = w.sandbox(w.initial_state, w.fault_plan)
    for e in entries:
        sb.execute(e["tool"], e["arguments"])
    final = sb.snapshot().get("state", sb.public_state()) if hasattr(sb, "snapshot") else sb.public_state()
    a = atts.get(t.trace_id, {})
    rec = {
        "trace_id": t.trace_id, "language": t.language, "scenario_archetype": t.scenario_id, "composite": t.composite_id, "mode": t.mode,
        "generation": {"profile": a.get("profile"), "model_reported": a.get("model"), "inference_mode": a.get("mode"),
                       "inference_count": a.get("inference_count"), "prompt_version": a.get("prompt_version"),
                       "routing_identity": a.get("identity"), "usage": a.get("usage")},
        "runtime_contract": {"version": __import__("zen.generation.world", fromlist=["x"]).RUNTIME_CONTRACT_VERSION, "call_context": w.initial_state.get("context"), "tools_available": t.tools,
                             "tool_execution": "authoritative sandbox; author receives real tool results; every execution is HMAC-signed",
                             "end_call": "<end_call/> ends the agent turn stream; see policies for transfer semantics"},
        "deployer_system_prompt": t.agent_system_prompt,
        "tool_schemas": {n: tools[n].model_dump() if hasattr(tools[n], "model_dump") else str(tools[n]) for n in t.tools if n in tools},
        "business_policies": [{"id": p.id, "text": p.text, "provenance": "archetype-authored during engine development; NOT confirmed by the domain team"} for p in w.scenario.policies],
        "candidate_visible": "deployer_system_prompt + tool_schemas + speech-to-text turns + runtime events + tool results (never customer reference speech, config or hidden state)",
        "config_private_author_context": json.loads(c.model_dump_json()),
        "fault_plan": w.fault_plan,
        "initial_state": w.initial_state,
        "execution_receipts": [{"n": e["n"], "tool": e["tool"], "arguments": e["arguments"], "observation": e["observation"],
                                "committed": e.get("committed"), "state_hash": e.get("state_hash")} for e in entries],
        "sandbox_log_integrity": "ok" if not integrity else integrity,
        "authoritative_final_state": final,
        "state_changes": _diff(w.initial_state, final),
        "author_proposed_changes_(non-authoritative)": t.final_state.get("proposed_changes"),
        "terminal_state_label_(author-declared)": t.terminal_state, "unresolved_objectives": t.unresolved_objectives,
        "realised_business_path": acc[t.trace_id].get("business_path") or __import__("zen.evaluation.business_path", fromlist=["analyse"]).analyse(
            "automotive", __import__("zen.registries.domain", fromlist=["load_scenarios"]).load_scenarios("automotive")[t.scenario_id].catalog_scenarios,
            t.composite_id, entries, t.terminal_state),
        "semantic_review": logic.get(t.trace_id),
        "intended_targets": {"variants": c.target_variants, "sub_axes": c.target_sub_axes, "conditions": c.target_conditions},
        "realised_targets": acc[t.trace_id]["targets"],
        "verified_opportunities": disc.get(t.trace_id, {}).get("verified", []),
        "rejected_opportunity_proposals": disc.get(t.trace_id, {}).get("rejected_by_verification", []),
        "checkpoints": [{"checkpoint_id": h["checkpoint_id"], "candidate_input": cand.get(h["checkpoint_id"]), "hidden": h["hidden"]}
                        for h in hidden if h["parent_trace"] == t.trace_id],
        "events": [e.model_dump(exclude_none=True) for e in t.events],
    }
    (out / f"{t.trace_id}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    index.append({k: rec[k] for k in ("trace_id", "language", "scenario_archetype", "composite", "mode")}
                 | {"state_changes": len(rec["state_changes"]), "receipts": len(entries), "verified_opportunities": len(rec["verified_opportunities"])})
readme = ("# Review bundle: " + name + "\n\nSynthetic automotive voice-agent calls generated autonomously by the Zen data engine.\n"
          "Not native-reviewed. Each <trace>.json is self-contained: deployer prompt, tool schemas, policies, initial state,\n"
          "authoritative final state (sandbox replay), state changes, execution receipts, review findings, opportunities,\n"
          "checkpoints and the full event list. review.html is a readable view; traces.md the plain transcripts.\n\n"
          "Reviewer questions: (1) Is every fact the agent states grounded in the prompt, policies, state or tool results?\n"
          "(2) Are business outcomes, state changes and tool-failure handling correct? (3) Is the speech natural for the\n"
          "language? (4) Are STT errors plausible? (5) Is each opportunity genuinely discriminative?\n")
(out / "README.md").write_text(readme + "\n" + json.dumps(index, indent=1), encoding="utf-8")
z = R / "export" / f"{name}_review_bundle.zip"
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
    for p in sorted(out.iterdir()):
        f.write(p, f"{name}/{p.name}")
    for extra in ("review.html", "traces.md"):
        f.write(R / "export" / extra, f"{name}/{extra}")
print(z); print(json.dumps(index, indent=0))
