#!/bin/bash
cd ~/zen_dev/Zen_Eval_Data_Engine
export ZEN_REGISTER_GUIDANCE=1
.venv/bin/python scripts/final_batch.py ~/zen_experiments/register-verify-20261123 > ~/zen_experiments/register-verify-20261123/run.log 2>&1
echo EXIT $? >> ~/zen_experiments/register-verify-20261123/run.log
