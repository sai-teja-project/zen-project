#!/bin/bash
# usage: run_stage1.sh <A|B> ; refuses without the governor. Situations are copied from cplus-batch2 (same ids, same seeds).
set -euo pipefail; ARM=$1; E=$HOME/zen_experiments; O=$E/cplus-stage1-$ARM-20261124
: "${ZEN_SPEND_CAP_USD:?}" "${ZEN_BUDGET_LEDGER_DIRS:?}"
case ":$ZEN_BUDGET_LEDGER_DIRS:" in *":$O:"*) ;; *) echo "ledger dirs must include $O"; exit 2;; esac
mkdir -p "$O"; python3 - "$O" <<'P'
import json,os,sys
d=json.load(open(os.path.expanduser('~/zen_experiments/cplus-batch2-20261124/situations.json')))
for c in d['chosen']: c['customers']=['litellm-gemini-3.7-flash-customer']
d['note']='situations reused from cplus-batch2'; json.dump(d,open(sys.argv[1]+'/situations.json','w'),ensure_ascii=False,indent=1)
P
cd "$(dirname "$0")/../.."; ZEN_ARM=$ARM .venv/bin/python scripts/cplus_batch.py experiments/investigation/stage1.yaml "$O" generate
