#!/bin/bash
# Phase B4 (owner-approved $3.00 ALL-IN across everything below): 12 calls + colloquial A/B (4 plans x guidance on/off) + blind checks.
set -a; . ~/.litellm.env; set +a
cd ~/zen_dev/Zen_Eval_Data_Engine
export ZEN_AUDIT_PROFILE=vertex-gemini-4-hydrogen ZEN_FP_MODEL=vertex-gemini-4-hydrogen
OUT=~/zen_experiments/v25-phase-b4; CAP="--budget-usd 3.00 --budget-dirs $OUT"
echo "$(date +%T) main start" >> $OUT/status
.venv/bin/python scripts/v2_run.py $OUT --calls 12 --seed 1701 --profile zen-v2-skeleton --run-id v25-phase-b4 $CAP --mix-temporal-reschedule 2 --mix-core-faults 2 > $OUT/run.log 2>&1
echo "$(date +%T) main exit $?" >> $OUT/status
ZEN_STORYLINE_CODE=1 ZEN_AUTHOR_GUIDANCE=1 .venv/bin/python scripts/v2_run.py $OUT/ab_on --calls 4 --seed 1801 --profile zen-v2-skeleton --run-id v25-b4-ab-on $CAP --no-world-register > $OUT/ab_on.log 2>&1
echo "$(date +%T) ab_on exit $?" >> $OUT/status
ZEN_STORYLINE_CODE=1 ZEN_AUTHOR_GUIDANCE=0 .venv/bin/python scripts/v2_run.py $OUT/ab_off --calls 4 --seed 1801 --profile zen-v2-skeleton --run-id v25-b4-ab-off $CAP --no-world-register > $OUT/ab_off.log 2>&1
echo "$(date +%T) ab_off exit $?" >> $OUT/status
export ZEN_BLIND_JUDGE=vertex-gemini-4-neon ZEN_SPEND_CAP_USD=3.00 ZEN_BUDGET_LEDGER_DIRS=$OUT
.venv/bin/python scripts/blind_preference.py $OUT ~/zen_experiments/group1-b2 $OUT/blind --old-rescore ~/zen_experiments/v25-phase-b/old_b2_rescore.json > $OUT/blind.log 2>&1
echo "$(date +%T) blind exit $?" >> $OUT/status
.venv/bin/python scripts/blind_preference.py $OUT/ab_on $OUT/ab_off $OUT/ab_blind --all-new --pair-by-plan > $OUT/ab_blind.log 2>&1
echo "$(date +%T) ab_blind exit $?" >> $OUT/status
ZEN_NO_SPEND=1 .venv/bin/python -c "
import sys,json,pathlib,asyncio; sys.path.insert(0,'src')
from zen.qa import diagnose as D
run=pathlib.Path('$OUT'); fp=json.loads((run/'diagnosis/diagnosis.json').read_text()).get('fp',[]) if (run/'diagnosis/diagnosis.json').exists() else []
D.fp_check=lambda *a,**k: asyncio.sleep(0, result=fp)
print(D.report(run,'(in-run labels)',0.10))" >> $OUT/run.log 2>&1
echo "$(date +%T) done" >> $OUT/status
