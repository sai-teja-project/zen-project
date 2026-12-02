"""Re-run the per-call diagnostic invariants on a stored run without writing anything (amendment 16 report; no model calls).
Usage: invariants_rerun.py <run> [<out.json>]   prints each red invariant per call (counts and ids; no call text)."""
import json, shutil, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from zen.live import diagnostics as D  # noqa: E402


def reds(run: Path) -> dict:
    b = D.build(run, write=False); out = {}
    for pid, c in b["calls"].items():
        out[pid] = {i["id"]: i.get("detail") for i in c["invariants"] if i.get("ok") is False}
    return out


if __name__ == "__main__":
    r = reds(Path(sys.argv[1]).expanduser())
    if len(sys.argv) > 2: Path(sys.argv[2]).expanduser().write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str))
    for pid, v in r.items():
        for k, d in v.items():
            if k == "no_production_text_in_external_requests": d = [{"where": x.get("where"), "reason": x.get("reason")} for x in d or []]
            print(pid, k, json.dumps(d, ensure_ascii=False, default=str)[:300])
