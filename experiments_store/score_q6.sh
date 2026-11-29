cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a; E=~/zen_experiments
.venv/bin/python scripts/conversation_scorecard.py $E/scorecard "q6=$E/screening-q6-structural/S*__C__a*.json" "q6fresh=$E/screening-q6fresh/S*__C__a*.json" "q5fresh=$E/screening-q5fresh/S*__C__a*.json" > $E/scorecard_q6.log 2>&1
.venv/bin/python scripts/realism_discrimination.py $E/realism-disc-q6 "q4=$E/screening-q4-acts/S*__C__a*.json" "q5=$E/screening-q5-realize/S*__C__a*.json" "q6=$E/screening-q6-structural/S*__C__a*.json" --pairs 24 --real-good --real-auto > $E/realism-disc-q6.log 2>&1
echo "== SCORE Q6 DONE" >> $E/scorecard_q6.log
