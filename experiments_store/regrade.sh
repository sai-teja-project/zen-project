cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a
.venv/bin/python scripts/regrade_frozen.py ~/zen_experiments/hi10-20261122/REGRADE_SET.json ~/zen_experiments/reliability-20261123/regrade 3 > ~/zen_experiments/regrade.log 2>&1
echo EXIT $? >> ~/zen_experiments/regrade.log
