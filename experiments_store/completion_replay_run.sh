cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a
.venv/bin/python scripts/completion_replay.py ~/zen_experiments/completion-replay-20261123 4.0 ~/zen_experiments/author-pilot-20261123/downstream ~/zen_experiments/hi10-20261122/downstream > ~/zen_experiments/completion-replay-20261123.log 2>&1
echo "EXIT $?" >> ~/zen_experiments/completion-replay-20261123.log
