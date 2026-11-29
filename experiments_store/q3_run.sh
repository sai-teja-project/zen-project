cd ~/zen_dev/Zen_Eval_Data_Engine
set -a; . ~/.litellm.env; set +a
P=~/zen_private_prod/interaction_resources
export ZEN_CUSTOMER_EXEMPLARS=$P/exemplars_customer_prod_v1.json ZEN_AGENT_EXEMPLARS=$P/exemplars_agent_prod_v1.json ZEN_DEPLOYER_PROMPT=2
for s in SIT-SALES-01 SIT-ESTIMATE-01 SIT-COMPLAINT-01 SYN-414605FD-L SYN-4EB975CB-L SYN-2617A067-L SYN-320C17ED SYN-6B19BC31; do
  ls ~/zen_experiments/screening-q3-agated/${s}__A__a*.json >/dev/null 2>&1 || .venv/bin/python scripts/run_screening.py experiments/screening_q3_agated.yaml --only $s,A
done
echo "== SCREEN DONE"
.venv/bin/python scripts/measure_downstream.py ~/zen_experiments/q3/downstream $(ls ~/zen_experiments/screening-q3-agated/S*__A__a*.json)
echo "== DOWNSTREAM DONE"
