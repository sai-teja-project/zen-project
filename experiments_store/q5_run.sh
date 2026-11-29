cd ~/zen_dev/Zen_Eval_Data_Engine
set -a; . ~/.litellm.env; set +a
P=~/zen_private_prod/interaction_resources
export ZEN_CUSTOMER_FRAMING=conversational ZEN_CUSTOMER_EXEMPLARS=$P/exemplars_customer_prod_v1.json ZEN_AGENT_EXEMPLARS=$P/exemplars_agent_prod_v1.json ZEN_DEPLOYER_PROMPT=2 ZEN_ACT_MODEL=$PWD/registries/behaviour/dialogue_act_model_v1.json ZEN_AGENT_PLAN=1 ZEN_REALIZE=1
for s in SIT-SALES-01 SIT-ESTIMATE-01 SIT-COMPLAINT-01 SYN-414605FD-L SYN-4EB975CB-L SYN-2617A067-L SYN-320C17ED SYN-6B19BC31; do
  ls ~/zen_experiments/screening-q5-realize/${s}__C__a*.json >/dev/null 2>&1 || .venv/bin/python scripts/run_screening.py experiments/screening_q5_realize.yaml --only $s,C
done
echo "== MATCHED DONE"
.venv/bin/python scripts/diagnostic_batch.py ~/zen_experiments/q5fresh "A07.S04,A07.S05;A03.S02,A05.S06"
echo "== FRESH DONE"
.venv/bin/python scripts/measure_downstream.py ~/zen_experiments/q5/downstream $(ls ~/zen_experiments/screening-q5-realize/S*__C__a*.json)
echo "== DOWNSTREAM DONE"
