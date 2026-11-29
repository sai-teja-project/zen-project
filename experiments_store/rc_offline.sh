cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a
E=~/zen_experiments
.venv/bin/python scripts/realism_control_offline.py $E/realism-control-offline "DEV_hi10=$E/screening-hi10-20261122/S*__C__a1.json" "UNSEEN_verify5_final=$E/screening-verify5-20261122/S*__C__a1.json" > $E/rc_offline.log 2>&1
echo EXIT $? >> $E/rc_offline.log
