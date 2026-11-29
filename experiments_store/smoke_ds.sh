cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a; export ZEN_CUSTOMER_FRAMING=conversational ZEN_DEPLOYER_PROMPT=2
.venv/bin/python scripts/measure_downstream.py ~/zen_experiments/final-smoke-20261122/downstream ~/zen_experiments/screening-final-smoke-20261122/SYN-D12CAF39__C__a3.json > ~/zen_experiments/smoke_ds.log 2>&1
echo EXIT $? >> ~/zen_experiments/smoke_ds.log
