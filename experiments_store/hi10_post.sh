cd ~/zen_dev/Zen_Eval_Data_Engine
until grep -q "^EXIT" ~/zen_experiments/hi10-20261122.log; do sleep 60; done
.venv/bin/python scripts/field_test_report.py ~/zen_experiments/screening-hi10-20261122 ~/zen_experiments/hi10-20261122 > ~/zen_experiments/hi10_fieldtest.log 2>&1
.venv/bin/python -m pytest -q tests > ~/zen_experiments/hi10_pytest.log 2>&1
echo "POST DONE $(date -u)" >> ~/zen_experiments/hi10_fieldtest.log
