cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a; E=~/zen_experiments
.venv/bin/python scripts/conversation_scorecard.py $E/scorecard "q4=$E/screening-q4-acts/S*__C__a*.json" "q5=$E/screening-q5-realize/S*__C__a*.json" > $E/scorecard_base.log 2>&1
echo "== SCORE BASE DONE" >> $E/scorecard_base.log
