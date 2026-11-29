#!/bin/bash
while true; do
 c=$(python3 -c "
import json,glob
t=0
for f in glob.glob('/home/sai_teja2_nobroker_in/zen_experiments/*register-verify-20261123*/**/api_ledger.jsonl',recursive=True):
  t+=sum((json.loads(l).get('cost_usd') or 0) for l in open(f) if l.strip())
print(round(t,3))")
 echo "$(date +%T) $c" > ~/zen_experiments/register-verify-20261123/SPEND.txt
 if python3 -c "import sys;sys.exit(0 if $c>=7.9 else 1)"; then tmux kill-session -t regverify; echo "CAP STOP at $c" >> ~/zen_experiments/register-verify-20261123/run.log; exit; fi
 tmux has-session -t regverify 2>/dev/null || exit
 sleep 15
done
