cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a
export ZEN_CUSTOMER_FRAMING=conversational ZEN_DEPLOYER_PROMPT=2 ZEN_TRANSCRIPT_FORMAT=1
.venv/bin/python scripts/author_pilot.py ~/zen_experiments/author-pilot-20261123 > ~/zen_experiments/author-pilot-20261123.log 2>&1
echo "EXIT $?" >> ~/zen_experiments/author-pilot-20261123.log
