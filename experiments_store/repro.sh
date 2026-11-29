cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a; export ZEN_CUSTOMER_FRAMING=conversational ZEN_DEPLOYER_PROMPT=2
S=~/zen_experiments/screening-hi10-20261122; O=~/zen_experiments/reliability-20261123
.venv/bin/python scripts/discovery_repeat.py $O/repeat 2 $S/SYN-9A032D7B__C__a1.json $S/SYN-2F2E446C__C__a1.json > ~/zen_experiments/repro.log 2>&1
ZEN_DISCOVERY_EXHAUSTIVE=1 .venv/bin/python scripts/measure_downstream.py $O/e22-requal $S/SYN-9C7EA329__C__a1.json >> ~/zen_experiments/repro.log 2>&1
echo EXIT $? >> ~/zen_experiments/repro.log
