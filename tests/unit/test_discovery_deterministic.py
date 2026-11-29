"""Owner condition 2 (2026-11-27): discovery is code-only and deterministic. The same trace gives byte-identical items,
also across processes with different hash seeds, and with every provider call blocked (ZEN_NO_SPEND=1)."""
import copy
import json
import os
import subprocess
import sys
from pathlib import Path

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "v2"
SCRIPT = r'''
import json, os, sys
sys.path.insert(0, "src")
from zen.schemas.trace import Trace
from zen.evaluation import designed_items as DI
from zen.evaluation.discovery import candidates
d = json.loads(open(sys.argv[1]).read()); tr = d["trace"]
t = Trace.model_validate(tr)
rd = {"trace": tr, "runtime_decisions": d.get("runtime_decisions") or [], "ended_by": tr.get("ended_by")}
loc = DI.locate(rd, t, candidates(t)); items = DI.derive(rd, t)
print(json.dumps({"located": loc, "items": items}, ensure_ascii=False, sort_keys=True, default=str))
'''


def _run(path, seed):
    env = {**os.environ, "ZEN_NO_SPEND": "1", "ZEN_V2": "1", "ZEN_PROFILE": "zen-v2", "PYTHONHASHSEED": str(seed)}
    r = subprocess.run([sys.executable, "-c", SCRIPT, str(path)], capture_output=True, text=True, env=env,
                       cwd=Path(__file__).resolve().parents[2], timeout=240)
    assert r.returncode == 0, r.stderr[-2000:]
    return r.stdout


def test_discovery_twice_is_byte_identical():
    files = sorted(FIX.glob("*.json"))[:3]
    assert files, "no v2 trace fixtures"
    for f in files:
        a, b = _run(f, 1), _run(f, 2)
        assert a == b, f"{f.name}: discovery differs between two runs"
        assert json.loads(a)["items"] is not None
