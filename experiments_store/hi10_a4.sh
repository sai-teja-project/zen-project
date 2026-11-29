cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a; export ZEN_CUSTOMER_FRAMING=conversational ZEN_DEPLOYER_PROMPT=2
S=~/zen_experiments/screening-hi10-20261122
.venv/bin/python scripts/measure_downstream.py ~/zen_experiments/hi10-20261122/downstream-A4-anchored $S/SYN-9A032D7B__C__a1.json $S/SYN-9C7EA329__C__a1.json $S/SYN-B9C48475__C__a1.json $S/SYN-F36AA006__C__a1.json > ~/zen_experiments/hi10_a4.log 2>&1
echo EXIT $? >> ~/zen_experiments/hi10_a4.log
