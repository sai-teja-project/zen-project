cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a; E=~/zen_experiments
C=$E/q2-rediscovery/qualified_checkpoints.jsonl,$E/q4/downstream/qualified_checkpoints.jsonl,$E/q4fresh/downstream/qualified_checkpoints.jsonl
.venv/bin/python scripts/multiturn_eval.py $E/multiturn-scale-deployer $C 24 deployer > $E/multiturn-scale-deployer.log 2>&1
.venv/bin/python scripts/multiturn_eval.py $E/multiturn-scale-zen $C 24 zen > $E/multiturn-scale-zen.log 2>&1
echo "== MT DONE" >> $E/multiturn-scale-zen.log
