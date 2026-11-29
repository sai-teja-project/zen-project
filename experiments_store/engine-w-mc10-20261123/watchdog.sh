#!/bin/bash
O=~/zen_experiments/engine-w-mc10-20261123
while true; do
 c=$(python3 -c "
import json,glob
print(round(sum((json.loads(l).get('cost_usd') or 0) for f in glob.glob('$O/**/api_ledger.jsonl',recursive=True) for l in open(f) if l.strip()),3))")
 echo "$(date +%T) $c" > $O/SPEND.txt
 if python3 -c "import sys;sys.exit(0 if $c>=11.0 else 1)"; then tmux kill-session -t engq; pkill -f "measure_downstream.py $O" ; echo "WATCHDOG CAP STOP at $c" >> $O/run.log; exit; fi
 tmux has-session -t engq 2>/dev/null || exit
 sleep 10
done
