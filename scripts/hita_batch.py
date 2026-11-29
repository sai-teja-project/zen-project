"""Process one exp9-hita batch: leakage audit, ingest, validate, hash check, targets, then build logic-review and
discovery inputs restricted to this batch. Usage: hita_batch.py <n> prepare|report"""
import glob, json, os, re, subprocess, sys
from pathlib import Path
B = int(sys.argv[1]); MODE = sys.argv[2]
ROOT = Path.cwd(); TASKS = Path("/tmp/claude-1000/-home-saiteja-Documents-Zen-Eval-Data-Engine/63ae4626-00d6-4259-9265-26d01c66446b/tasks")
ids = json.load(open("data/experiments/hita/batches.json"))["batches"][B - 1]
OUT = Path(f"data/experiments/hita/batch{B}"); OUT.mkdir(parents=True, exist_ok=True)
env = {**os.environ, "PATH": f"{ROOT}/.venv/bin:" + os.environ["PATH"], "ZEN_PROMPT_VERSION": "trace_generation/v5", "ZEN_AUTHORITATIVE_TOOLS": "exp9-hita"}
if MODE == "prepare":
    # 1. leakage audit of every author transcript that worked on one of this batch's configs
    outs = [p for p in glob.glob(str(TASKS / "*.output")) if any(i in open(p, errors="ignore").read(4000) for i in ids)]
    audit = subprocess.run([".venv/bin/python", "scripts/audit_author_tools.py", *outs], capture_output=True, text=True).stdout
    (OUT / "leakage_audit.txt").write_text(audit)
    print("transcripts audited:", len(outs), "| with OTHER calls:", sum("OTHER: none" not in l for l in audit.splitlines()))
    # 2. ingest + validate (whole dataset is idempotent; only new responses become traces)
    subprocess.run(["zen", "generate", "--dataset", "exp9-hita", "--provider", "subagent-exp9-hita"], env=env, capture_output=True)
    subprocess.run(["zen", "validate", "--dataset", "exp9-hita"], env=env, capture_output=True)
    froz = json.load(open("data/experiments/hita/FREEZE.json"))
    import hashlib
    print("configs hash unchanged:", hashlib.sha256(open("data/datasets/exp9-hita/configs.jsonl", "rb").read()).hexdigest() == froz["configs_sha256"])
    # 3. restrict logic review + discovery to this batch
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, read_jsonl
    cf = {c["config_id"]: c for c in read_jsonl(Dataset("exp9-hita").configs)}
    acc = [t for t in read_jsonl(Dataset("exp9-hita").validated, Trace) if t.provenance.config_id in ids]
    raw = [t for t in read_jsonl(Dataset("exp9-hita").raw, Trace) if t.provenance.config_id in ids]
    print("responses ingested:", len(raw), "| accepted:", len(acc), "| missing:", len(ids) - len({t.provenance.config_id for t in raw}))
    head = Path("prompts/semantic_validation/logic_review_v3.md").read_text(); items = []
    for t in acc:
        c = cf[t.provenance.config_id]
        L = [f"===== {t.trace_id} ({t.language}, {t.mode}) =====", "PRIVATE AUTHORING CONTEXT: " + json.dumps({"scenario": t.scenario_id, "customer": c.get("customer"), "environment": c.get("environment"), "business": c.get("business"), "targets": c.get("target_variants")}, ensure_ascii=False),
             "AGENT'S RECORDS: " + re.sub(r"\s+", " ", t.agent_system_prompt.split("## Workflow")[0])[-600:], "CALL:"]
        for e in t.events:
            if e.type == "customer_speech": L.append(f"{e.id} CUSTOMER SAID: {e.reference_text}")
            elif e.type == "stt_final": L.append(f"{e.id} (agent received via STT: {e.text})")
            elif e.type == "agent_generated": L.append(f"{e.id} AGENT: {e.raw_text}")
            elif e.type == "tool_call": L.append(f"{e.id} TOOL CALL {e.tool_name} {json.dumps(e.arguments, ensure_ascii=False)}")
            elif e.type in ("tool_result", "tool_error"): L.append(f"{e.id} TOOL {e.type[5:].upper()} {json.dumps(e.result if e.result is not None else e.error, ensure_ascii=False)[:300]}")
            elif e.type in ("no_input", "tts_interrupted"): L.append(f"{e.id} [{e.type}]")
        items.append("\n".join(L))
    d = Path("data/handoff/hita-logic"); d.mkdir(parents=True, exist_ok=True)
    half = (len(items) + 1) // 2
    for k, chunk in enumerate((items[:half], items[half:]), 1):
        if chunk: (d / f"B{B}-{k}.prompt.md").write_text(head + "\n\n" + "\n\n".join(chunk))
    # discovery: render only this batch's accepted traces
    sys.path.insert(0, "scripts"); import run_discovery as rd
    from zen.evaluation.discovery import build_prompt, candidates
    H = Path(f"data/handoff/discovery-hita-b{B}"); H.mkdir(parents=True, exist_ok=True)
    rd.HANDOFF = H
    keep = {t.trace_id for t in acc}
    orig = rd._valid
    rd._valid = lambda ds: [x for x in orig(ds) if x[0].trace_id in keep]
    rd.render(10, ["exp9-hita"])
