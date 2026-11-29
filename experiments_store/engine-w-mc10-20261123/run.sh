#!/bin/bash
cd ~/zen_dev/Zen_Eval_Data_Engine
export ZEN_SPEND_CAP_USD=11.0
.venv/bin/python scripts/engine_w_mc10.py /home/sai_teja2_nobroker_in/zen_experiments/engine-w-mc10-20261123 > /home/sai_teja2_nobroker_in/zen_experiments/engine-w-mc10-20261123/run.log 2>&1
echo EXIT $? >> /home/sai_teja2_nobroker_in/zen_experiments/engine-w-mc10-20261123/run.log
