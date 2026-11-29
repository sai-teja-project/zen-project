#!/bin/bash
# V3-T2 (owner-approved $2.00 HARD CAP all-in): per-turn gating on zen-v3, same seed/configs/plants as V3-T1.
# Hydrogen caller (LOW), Sonnet reference agent (low), Hydrogen LOW blocking audit, blind check by Neon AND DeepSeek.
set -a; . ~/.litellm.env; set +a
cd ~/zen_dev/Zen_Eval_Data_Engine
export ZEN_V3_PER_TURN=1 ZEN_AUDIT_PROFILE=vertex-gemini-4-hydrogen ZEN_FP_MODEL=vertex-gemini-4-hydrogen
OUT=$HOME/zen_experiments/v3-t2
echo "$(date +%T) generation start" >> $OUT/status
.venv/bin/python scripts/v2_run.py $OUT --calls 12 --seed 2001 --profile zen-v3 --run-id v3-t2 --budget-usd 2.00 --budget-dirs $OUT --mix-temporal-reschedule 2 --mix-core-faults 2 > $OUT/run.log 2>&1
echo "$(date +%T) generation exit $?" >> $OUT/status
ZEN_BLIND_JUDGES=vertex-gemini-4-neon,litellm-deepseek-v4.1-flash-panel ZEN_SPEND_CAP_USD=2.00 ZEN_BUDGET_LEDGER_DIRS=$OUT .venv/bin/python scripts/blind_preference.py $OUT ~/zen_experiments/group1-b2 $OUT/blind --old-rescore ~/zen_experiments/v25-phase-b/old_b2_rescore.json > $OUT/blind.log 2>&1
echo "$(date +%T) blind exit $?" >> $OUT/status
ZEN_NO_SPEND=1 .venv/bin/python -c "
import sys,json,pathlib,asyncio; sys.path.insert(0,'src')
from zen.qa import diagnose as D
run=pathlib.Path('$OUT'); fp=json.loads((run/'diagnosis/diagnosis.json').read_text()).get('fp',[]) if (run/'diagnosis/diagnosis.json').exists() else []
D.fp_check=lambda *a,**k: asyncio.sleep(0, result=fp)
print(D.report(run,'(in-run labels)',0.10))" >> $OUT/run.log 2>&1
echo "$(date +%T) done" >> $OUT/status
