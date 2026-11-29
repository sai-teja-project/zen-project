cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a
export ZEN_PLAN='[{"package":"AUT-ARCH-RESCHEDULE","targets":["A07.S04"],"purpose":"rescheduling with strict callback timing"},
{"package":"AUT-ARCH-ESTIMATE","targets":["A05.S02"],"purpose":"repair estimate and possibly declined work"},
{"package":"AUT-ARCH-SALES-EMI","targets":["A07.S05"],"purpose":"sales, exchange and EMI (C02, narrow approval)"},
{"package":"AUT-ARCH-COMPLAINT-REOPEN","targets":["A01.S02"],"purpose":"complaint handling"},
{"package":"AUT-ARCH-RSA-EXPIRED","targets":["A04.S01"],"purpose":"roadside assistance (Option A)"},
{"package":"AUT-ARCH-BOOKING-CANCEL","targets":["A02.S02"],"purpose":"booking status and cancellation (C05)"},
{"package":"AUT-GRD-C22","targets":["A08.S01"],"purpose":"booking status and balance/documents (C22)"},
{"package":"AUT-ARCH-BILL-DISPUTE","targets":["A03.S05"],"purpose":"bill dispute (C18)"},
{"package":"AUT-ARCH-DELIVERY-BLOCKED","targets":["A01.S01"],"purpose":"delivery blocked by payment/documents (C06)"},
{"package":"AUT-ARCH-ESTIMATE","targets":["A04.S02"],"purpose":"second repair estimate (declined work opportunity)"}]'
.venv/bin/python scripts/final_batch.py ~/zen_experiments/hi10-20261122 >> ~/zen_experiments/hi10-20261122.log 2>&1
echo "EXIT $?" >> ~/zen_experiments/hi10-20261122.log
