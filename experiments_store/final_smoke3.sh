cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a
export ZEN_CUSTOMER_FRAMING=conversational ZEN_CUSTOMER_EXEMPLARS=$HOME/zen_private_prod/interaction_resources/exemplars_customer_prod_v1.json ZEN_AGENT_EXEMPLARS=$HOME/zen_private_prod/interaction_resources/exemplars_agent_prod_v1.json ZEN_DEPLOYER_PROMPT=2 ZEN_ACT_MODEL=$PWD/registries/behaviour/dialogue_act_model_v1.json ZEN_AGENT_PLAN=1 ZEN_REALIZE=4 ZEN_TRANSCRIPT_FORMAT=1 ZEN_SELF_CHECK=1
.venv/bin/python scripts/run_screening.py experiments/final-smoke-20261122.yaml --only SYN-D12CAF39,C --attempt-offset 2 >> ~/zen_experiments/final-smoke-20261122.log 2>&1
echo "EXIT3 $?" >> ~/zen_experiments/final-smoke-20261122.log
