cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a; E=~/zen_experiments
.venv/bin/python scripts/realism_discrimination.py $E/realism-disc "q2treat=$E/screening-q2-treatment/S*__C__a*.json" "q4=$E/screening-q4-acts/S*__C__a*.json" --pairs 24 > $E/realism-disc.log 2>&1
echo "== DISC DONE" >> $E/realism-disc.log
.venv/bin/python -m pytest -q -p no:cacheprovider tests > $E/pytest.log 2>&1; echo "== PYTEST DONE" >> $E/pytest.log
