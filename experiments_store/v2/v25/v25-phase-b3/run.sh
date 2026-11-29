#!/bin/bash
# Phase B3 (owner-approved $2.00 all-in): 12 calls, every fix, Sonnet author, Hydrogen LOW audit, Neon MEDIUM blind check;
# diagnose runs inside v2_run (FP check <= $0.10 inside the cap) and again after the blind check (free) to include its reasons.
set -a; . ~/.litellm.env; set +a
cd ~/zen_dev/Zen_Eval_Data_Engine
export ZEN_AUDIT_PROFILE=vertex-gemini-4-hydrogen ZEN_FP_MODEL=vertex-gemini-4-hydrogen
OUT=~/zen_experiments/v25-phase-b3
echo "$(date +%T) generation start" >> $OUT/status
.venv/bin/python scripts/v2_run.py $OUT --calls 12 --seed 1601 --profile zen-v2-skeleton --run-id v25-phase-b3 --budget-usd 1.85 --mix-temporal-reschedule 2 --mix-core-faults 2 > $OUT/run.log 2>&1
echo "$(date +%T) generation exit $?" >> $OUT/status
ZEN_BLIND_JUDGE=vertex-gemini-4-neon ZEN_SPEND_CAP_USD=2.00 ZEN_BUDGET_LEDGER_DIRS=$OUT .venv/bin/python scripts/blind_preference.py $OUT ~/zen_experiments/group1-b2 $OUT/blind --old-rescore ~/zen_experiments/v25-phase-b/old_b2_rescore.json > $OUT/blind.log 2>&1
echo "$(date +%T) blind exit $?" >> $OUT/status
cp $OUT/DIAGNOSIS_REPORT.md $OUT/DIAGNOSIS_REPORT.in_run.md 2>/dev/null
ZEN_NO_SPEND=1 .venv/bin/python -c "
import sys,json,pathlib; sys.path.insert(0,'src')
from zen.qa import diagnose as D
run=pathlib.Path('$OUT'); fp=json.loads((run/'diagnosis/diagnosis.json').read_text()).get('fp',[]) if (run/'diagnosis/diagnosis.json').exists() else []
D.fp_check=lambda *a,**k: __import__('asyncio').sleep(0, result=fp)      # keep the in-run FP labels; no second paid check
print(D.report(run,'(in-run labels)',0.10))" >> $OUT/run.log 2>&1
echo "$(date +%T) diagnose exit $?" >> $OUT/status
