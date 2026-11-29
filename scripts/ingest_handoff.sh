#!/usr/bin/env bash
# Ingest handoff responses WITHOUT destroying history: previous attempts/raw traces are archived with a timestamp.
# Usage: scripts/ingest_handoff.sh <dataset> <profile> [prompt_version]
set -e
cd "$(dirname "$0")/.."
export PATH="$PWD/.venv/bin:$PATH"
D=$1; P=$2; export ZEN_PROMPT_VERSION=${3:-trace_generation/v2}
TS=$(date +%Y%m%dT%H%M%S)
mkdir -p data/datasets/$D/history
for f in attempts.jsonl traces/raw.jsonl traces/validated.jsonl traces/rejected.jsonl validation_reports.jsonl; do
  [ -f data/datasets/$D/$f ] && mv data/datasets/$D/$f data/datasets/$D/history/$TS.$(basename $f)
done
zen generate --dataset $D --provider $P >/dev/null || true
zen validate --dataset $D | head -4
