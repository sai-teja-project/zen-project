#!/usr/bin/env bash
# Ingest handoff responses for a dataset, validate, and print errors/warnings and observed complexity.
set -e
cd "$(dirname "$0")/.."
export PATH="$PWD/.venv/bin:$PATH"
D=$1
rm -f data/datasets/$D/attempts.jsonl data/datasets/$D/traces/raw.jsonl
zen generate --dataset $D --provider claude-code-handoff >/dev/null
zen validate --dataset $D | head -4
python3 - "$D" <<'PY'
import json, sys
d = sys.argv[1]
for l in open(f"data/datasets/{d}/traces/rejected.jsonl"):
    r = json.loads(l); print("REJ", r["config_id"], [(e["code"], e["event_id"], e["message"][:170]) for e in r["errors"]])
for l in open(f"data/datasets/{d}/validation_reports.jsonl"):
    r = json.loads(l)
    for w in r["warnings"]: print("WARN", r["trace_id"], w["code"], w["message"][:140])
for l in open(f"data/datasets/{d}/traces/validated.jsonl"):
    t = json.loads(l); print(" ", t["language"], t["scenario_id"][9:], t["intended_complexity"], "->", t["observed"]["level"], t["observed"]["customer_turns"], "turns", t["observed"]["phenomena"])
PY
