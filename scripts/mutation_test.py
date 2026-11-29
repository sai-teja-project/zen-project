"""Run assertion mutation testing on an engine run's checkpoints. Usage: python scripts/mutation_test.py <run> <gen_profile> <judge_profile> <out_dir>"""
import asyncio, json, sys
from pathlib import Path
from zen.evaluation.mutation import run
name, gen, judge, out = sys.argv[1:5]; out = Path(out); out.mkdir(parents=True, exist_ok=True)
rep = asyncio.run(run(name, gen, judge, ledger_path=out / "ledger.jsonl"))
(out / "REPORT.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
print(json.dumps({k: v for k, v in rep.items() if k != "results"}, indent=1))
