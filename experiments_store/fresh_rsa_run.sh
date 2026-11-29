cd ~/zen_dev/Zen_Eval_Data_Engine; set -a; . ~/.litellm.env; set +a
export ZEN_FRESH_ARCH=AUT-ARCH-RSA-EXPIRED ZEN_FRESH_TARGETS=A03.S01,A03.S05
.venv/bin/python scripts/fresh_batch.py ~/zen_experiments/fresh-hi-r3-20261122-rsa 1 >> ~/zen_experiments/fresh-hi-r3-20261122-rsa.log 2>&1
echo "EXIT $?" >> ~/zen_experiments/fresh-hi-r3-20261122-rsa.log
