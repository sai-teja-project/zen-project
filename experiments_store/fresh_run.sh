cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a
.venv/bin/python scripts/fresh_batch.py ~/zen_experiments/fresh-hi-r3-20261122 10 >> ~/zen_experiments/fresh-hi-r3-20261122.log 2>&1
echo "EXIT $?" >> ~/zen_experiments/fresh-hi-r3-20261122.log
