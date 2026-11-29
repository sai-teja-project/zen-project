cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a
.venv/bin/python scripts/label_production.py ~/zen_private_prod/production_labels ~/zen_dev/Zen_Eval_Data_Engine/registries/linguistic/production_labels_automotive_v1.json > ~/zen_experiments/label.log 2>&1
echo EXIT $? >> ~/zen_experiments/label.log
