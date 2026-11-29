"""Step 1c (2026-11-25): item-validity judge panel. Families that passed the strict routing check (mv1/1c/ROUTING_CHECK.json) are used;
GLM and MiniMax aliases routed to Gemini 3.6 Flash and stay blocked, so this run is a 1-family panel (Gemini). Per item the judge sees the
agent view up to the boundary, the reference reply, the sub-axis definition and the item's checks, and answers: is this a valid test of
<sub-axis> at this turn, and is the check correct? Refuses to run without the spend governor.
Usage: ZEN_SPEND_CAP_USD=.. ZEN_BUDGET_LEDGER_DIRS=<root> judge_1c.py <qualified_checkpoints.jsonl> <out_dir> <profile> [<profile> ...]"""
import asyncio, json, os, sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.providers import governor
if not governor.enabled():
    sys.exit("refusing to run: ZEN_SPEND_CAP_USD and ZEN_BUDGET_LEDGER_DIRS must be set")
from zen.evaluation.mutation import _reference, _view
from zen.generation.generator import extract_json
from zen.providers.base import LLMRequest, make_client
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.checkpoint import Checkpoint, Message

VERSION = "item-judge/1"
Q = """You audit ONE item of a benchmark for LLM voice agents (Hindi automotive phone calls). The model under test sees what the agent
saw up to this turn and must write the agent's next turn; the item's checks then grade that reply.

Sub-axis tested: {sid} {name}: {definition}

What the agent could see (system prompt excerpt, tools, recent conversation):
{view}

Reference next reply (one acceptable answer, not the only one): {ref}

The item's checks (all must pass): {checks}

Answer two questions:
1. valid_test: does THIS turn genuinely test {sid} (the behaviour is really at stake here), rather than something else?
2. check_correct: would these checks accept every reasonable correct reply AND reject replies that get {sid} wrong, without grading
   anything outside {sid}?
Output ONLY JSON: {{"valid_test": true|false, "check_correct": true|false, "problem": "<empty or one sentence>"}}"""


async def one(cp, cl, prof, out: Path, tax):
    fo = out / prof / f"{cp.checkpoint_id}.json"
    if fo.exists(): return json.loads(fo.read_text())
    sid = cp.hidden.applicable_sub_axis_ids[0]; sa = tax.sub_axis(sid)
    checks = [{"type": a.type, **({k: a.params.get(k) for k in ("criterion", "pass", "fail") if a.params.get(k)} if a.type == "semantic" else {"params": a.params})} for a in cp.hidden.assertions]
    res = {"version": VERSION, "judge": prof, "checkpoint_id": cp.checkpoint_id, "sub_axis": sid}
    try:
        r = await cl.complete(LLMRequest(system="Output only JSON.", stage="item_judge", max_tokens=2000, temperature=0.0, metadata={"ref": f"1c-{prof}-{cp.checkpoint_id}"},
                                         messages=[Message(role="user", content=Q.format(sid=sid, name=sa.name.strip(), definition=sa.definition[:500], view=_view(cp),
                                                                                         ref=json.dumps(_reference(cp), ensure_ascii=False), checks=json.dumps(checks, ensure_ascii=False)))]))
        d = extract_json(r.text); res.update({"valid_test": bool(d.get("valid_test")), "check_correct": bool(d.get("check_correct")), "problem": d.get("problem", "")})
        res["keep"] = res["valid_test"] and res["check_correct"]
    except Exception as e:  # noqa: BLE001
        res.update({"error": f"{type(e).__name__}: {e}"[:300]})
    fo.parent.mkdir(parents=True, exist_ok=True); fo.write_text(json.dumps(res, ensure_ascii=False, indent=1)); return res


async def main():
    src, out, profs = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
    cps = [Checkpoint.model_validate_json(l) for l in src.read_text().splitlines() if l.strip()]
    tax = load_taxonomy(); sem = asyncio.Semaphore(6)
    cls = {p: make_client(p, ledger_path=out / "api_ledger.jsonl", cache=True) for p in profs}
    async def lim(cp, p):
        async with sem: return await one(cp, cls[p], p, out, tax)
    res = await asyncio.gather(*(lim(c, p) for c in cps for p in profs))
    for p in profs:
        r = [x for x in res if x["judge"] == p]
        print(p, "keep", sum(bool(x.get("keep")) for x in r), "drop", sum(x.get("keep") is False for x in r), "error", sum("error" in x for x in r), flush=True)
    print("SPENT", round(governor.spent(), 4), flush=True)

asyncio.run(main())
