cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a
ZEN_SLOTS=0 .venv/bin/python scripts/final_batch.py ~/zen_experiments/final-smoke-20261122 >> ~/zen_experiments/final-smoke-20261122.log 2>&1
echo "EXIT $?" >> ~/zen_experiments/final-smoke-20261122.log
