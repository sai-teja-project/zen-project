#!/bin/bash
set -a; . ~/.litellm.env; set +a
cd ~/zen_dev/Zen_Eval_Data_Engine
export ZEN_AUDIT_PROFILE=vertex-gemini-4-hydrogen
OUT=~/zen_experiments/v25-phase-b
echo "$(date +%T) generation start" >> $OUT/status
.venv/bin/python scripts/v2_run.py $OUT --calls 15 --seed 1401 --profile zen-v2-skeleton --run-id v25-phase-b --budget-usd 2.08 > $OUT/run.log 2>&1
echo "$(date +%T) generation exit $?" >> $OUT/status
