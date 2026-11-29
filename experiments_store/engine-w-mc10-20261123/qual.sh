#!/bin/bash
cd ~/zen_dev/Zen_Eval_Data_Engine
export ZEN_TRANSCRIPT_FORMAT=1 ZEN_DEPLOYER_PROMPT=2
.venv/bin/python scripts/measure_downstream.py /home/sai_teja2_nobroker_in/zen_experiments/engine-w-mc10-20261123/downstream /home/sai_teja2_nobroker_in/zen_experiments/engine-w-mc10-20261123/calls/SYN-DC4186D8__W__a1.json /home/sai_teja2_nobroker_in/zen_experiments/engine-w-mc10-20261123/calls/SYN-557DCAB8__W__a1.json /home/sai_teja2_nobroker_in/zen_experiments/engine-w-mc10-20261123/calls/SYN-2E7A3ED5__W__a1.json > /home/sai_teja2_nobroker_in/zen_experiments/engine-w-mc10-20261123/qual.log 2>&1
echo EXIT $? >> /home/sai_teja2_nobroker_in/zen_experiments/engine-w-mc10-20261123/qual.log
