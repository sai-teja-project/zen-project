cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a; export ZEN_CUSTOMER_FRAMING=conversational ZEN_DEPLOYER_PROMPT=2
.venv/bin/python scripts/measure_downstream.py ~/zen_experiments/verify5-20261122/downstream-A2-A04S01 ~/zen_experiments/screening-verify5-20261122/SYN-7410BE3A__C__a1.json > ~/zen_experiments/a04_reval.log 2>&1
echo EXIT $? >> ~/zen_experiments/a04_reval.log
