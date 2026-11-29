"""Golden annotation over stored records. Usage: golden_annotate.py <out_dir> <label=record.json> ... ; needs the governor."""
import asyncio, hashlib, json, sys, os
from pathlib import Path
os.environ["ZEN_REASONING_BUDGET"] = "1"
from zen.evaluation import golden as G
from zen.providers import governor
from zen.providers.base import make_client
from zen.schemas.trace import Trace
from zen.simulation.privacy import PrivacyGuardClient, allowed_from
from zen.simulation.situation import build, load, situations_dir
if not governor.enabled():
    sys.exit("refusing to run without the governor")
out = Path(sys.argv[1]); sem = asyncio.Semaphore(3)


async def one(a):
    lab, f = a.split("=", 1); d = out / lab; d.mkdir(parents=True, exist_ok=True)
    if (d / "golden.json").exists():
        return
    rec = json.loads(Path(f).read_text()); t = Trace.model_validate(rec["trace"]); sit = load(situations_dir() / f"{rec['situation_id']}.yaml"); w = build(sit)
    ok = allowed_from(w.initial_state) | set(sit.synthetic_identifiers)
    mk = lambda p: PrivacyGuardClient(make_client(p, ledger_path=d / "api_ledger.jsonl", cache=False), ok, [])
    async with sem:
        try:
            g = await G.annotate(t, rec, w.tool_schemas, mk("litellm-sonnet"))
        except Exception as e:  # noqa: BLE001
            (d / "ERROR.txt").write_text(f"{type(e).__name__}: {e}"); print(lab, "ERROR", type(e).__name__, flush=True); return
        pick = [c for c in g["checkpoints"] if int(hashlib.sha256(f"{t.trace_id}|{c['boundary']}|rev1".encode()).hexdigest(), 16) % 5 == 0]
        rv = []
        for c in pick:
            try:
                rv.append(await G.review(t, c, w.tool_schemas, mk("litellm-gemini-3.7-flash")))
            except Exception as e:  # noqa: BLE001
                rv.append({"boundary": c["boundary"], "agree": None, "problems": [f"review failed: {type(e).__name__}"]})
    (d / "golden.json").write_text(json.dumps({**g, "reviews": rv}, ensure_ascii=False, indent=1)); (d / "golden.md").write_text(G.render(lab, t, rec, g, rv))
    from zen.qa.trace_export import build as tx, render as tr
    (d / "trace.md").write_text(tr(tx(rec, sit.model_dump(), {}), reveal=False))
    print(lab, "kept", len(g["checkpoints"]), "dropped", len(g["dropped"]), "reviewed", len(rv), "disagree", sum(r.get("agree") is False for r in rv), "spent", round(governor.spent(), 3), flush=True)


async def main():
    await asyncio.gather(*(one(a) for a in sys.argv[2:]))
asyncio.run(main())
