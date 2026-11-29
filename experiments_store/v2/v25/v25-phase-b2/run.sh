#!/bin/bash
# Phase B2 (owner-approved $2.00 all-in): 12 calls, skeleton profile with every review fix, Sonnet author, Hydrogen LOW audit,
# Neon MEDIUM blind check vs group1-b2 (twice, swapped). Generation capped at $1.80 so the blind check fits under $2.00.
set -a; . ~/.litellm.env; set +a
cd ~/zen_dev/Zen_Eval_Data_Engine
export ZEN_AUDIT_PROFILE=vertex-gemini-4-hydrogen
OUT=~/zen_experiments/v25-phase-b2
echo "$(date +%T) generation start" >> $OUT/status
.venv/bin/python scripts/v2_run.py $OUT --calls 12 --seed 1501 --profile zen-v2-skeleton --run-id v25-phase-b2 --budget-usd 1.80 > $OUT/run.log 2>&1
echo "$(date +%T) generation exit $?" >> $OUT/status
ZEN_BLIND_JUDGE=vertex-gemini-4-neon ZEN_SPEND_CAP_USD=2.00 ZEN_BUDGET_LEDGER_DIRS=$OUT .venv/bin/python scripts/blind_preference.py $OUT ~/zen_experiments/group1-b2 $OUT/blind --old-rescore ~/zen_experiments/v25-phase-b/old_b2_rescore.json > $OUT/blind.log 2>&1
echo "$(date +%T) blind exit $?" >> $OUT/status
