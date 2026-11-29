cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a
P=~/zen_private_prod/interaction_resources
export ZEN_CUSTOMER_FRAMING=conversational ZEN_CUSTOMER_EXEMPLARS=$P/exemplars_customer_prod_v1.json ZEN_AGENT_EXEMPLARS=$P/exemplars_agent_prod_v1.json ZEN_DEPLOYER_PROMPT=2 ZEN_ACT_MODEL=$PWD/registries/behaviour/dialogue_act_model_v1.json ZEN_AGENT_PLAN=1 ZEN_REALIZE=2 ZEN_TRANSCRIPT_FORMAT=1
for s in SIT-ESTIMATE-01 SIT-ESTIMATE-01-TP SIT-COMPLAINT-01 SYN-414605FD-L; do
  ls ~/zen_experiments/verify-opening/${s}__C__a*.json >/dev/null 2>&1 || .venv/bin/python scripts/run_screening.py experiments/verify_opening.yaml --only $s,C
done
echo "== VERIFY DONE"
