cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a
export ZEN_PLAN='[{"package":"AUT-ARCH-ESTIMATE","targets":["A05.S02"],"purpose":"complete service/repair workflow"},
{"package":"AUT-ARCH-RESCHEDULE","targets":["A04.S01"],"purpose":"booking/rescheduling with successful state transitions"},
{"package":"AUT-ARCH-RSA-EXPIRED","targets":["A02.S02"],"purpose":"roadside assistance with valid business state"},
{"package":"AUT-ARCH-SALES-EMI","targets":["A07.S05"],"purpose":"meaningful multi-scenario composition"},
{"package":"AUT-ARCH-COMPLAINT-REOPEN","targets":["A07.S04"],"purpose":"customer-driven opportunity requiring a later agent decision"}]'
.venv/bin/python scripts/final_batch.py ~/zen_experiments/verify5-20261122 >> ~/zen_experiments/verify5-20261122.log 2>&1
echo "EXIT $?" >> ~/zen_experiments/verify5-20261122.log
