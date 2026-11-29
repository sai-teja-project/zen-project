"""STOP 1 queue item 1: re-run the spec-rule gate offline on a batch's stored traces with spec-lines/1 added to the zen part of the
prompt. Read-only on the batch. Usage: spec_recheck.py <batch_dir>"""
import json, os, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
os.environ.update({"ZEN_PROFILE": "zen-v2", "ZEN_DOMAIN_CONTRACTS": "3", "ZEN_EVAL_CONTRACTS": "2", "ZEN_ANCHOR_FIX": "1", "ZEN_ANCHOR_MODE": "persistent",
                   "ZEN_VALIDATOR_FIX": "1", "ZEN_CHECK_LINT": "1"})
from zen.engine.spec_lines import block
from zen.engine.v2_gates import spec_rule_issues
from zen.evaluation import designed_items as DI
from zen.evaluation.tiers import tier_of
from zen.schemas.trace import Trace
from zen.simulation.engine import COACHING_MARKER

out = {"traces": 0, "before": 0, "after": 0, "missing_before": [], "missing_after": []}
for f in sorted((Path(sys.argv[1]) / "calls").glob("*.json")):
    d = json.loads(f.read_text()); tr = d["trace"]; t = Trace.model_validate(tr)
    rd = {"trace": tr, "runtime_decisions": [], "ended_by": None}
    items = [x for x in DI.derive(rd, t) if tier_of(x["sub_axis_id"]) != "out"]
    zen, _, rest = tr["agent_system_prompt"].partition(COACHING_MARKER)
    b = spec_rule_issues(tr, items)
    a = spec_rule_issues({**tr, "agent_system_prompt": zen + block(list(tr.get("tools") or [])) + (COACHING_MARKER + rest if rest else "")}, items)
    out["traces"] += 1; out["before"] += bool(b); out["after"] += bool(a)
    out["missing_before"] += [f"{f.stem}: {x}" for x in b]; out["missing_after"] += [f"{f.stem}: {x}" for x in a]
print(json.dumps(out, indent=1, ensure_ascii=False))
