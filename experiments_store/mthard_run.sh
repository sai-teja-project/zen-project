cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a; E=~/zen_experiments
C=$E/q6/downstream/qualified_checkpoints.jsonl,$E/q5/downstream/qualified_checkpoints.jsonl,$E/q5fresh/downstream/qualified_checkpoints.jsonl,$E/q4/downstream/qualified_checkpoints.jsonl,$E/q4fresh/downstream/qualified_checkpoints.jsonl
OUT=${OUT:-$E/multiturn-hard-v1}; N=${N:-20}
.venv/bin/python scripts/multiturn_hard.py $OUT $C $N SIM-31604226e1572f1a >> $OUT.log 2>&1
