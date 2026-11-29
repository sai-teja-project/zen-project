cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a; E=~/zen_experiments
.venv/bin/python scripts/realism_discrimination.py $E/realism-disc-good "q2treat=$E/screening-q2-treatment/S*__C__a*.json" "q4=$E/screening-q4-acts/S*__C__a*.json" "q5=$E/screening-q5-realize/S*__C__a*.json" --pairs 24 --real-good > $E/realism-disc-good.log 2>&1
echo "== DISC2 DONE" >> $E/realism-disc-good.log
