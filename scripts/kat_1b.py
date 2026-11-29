"""Step 1b (2026-11-25): known-answer tests for every item of a frozen set. Fresh replies, never the ones used to qualify the item.
Writer (DeepSeek) sees the agent view, the reference reply and the sub-axis definition, NOT the item's checks. Must-pass variants must
keep the reference's tool calls exactly (code) and every fact (Gemini verifier); must-fail replies each carry one targeted defect.
Grading = the item's own checks through the unchanged evaluator (Gemini judge). Item passes iff all valid must_pass PASS and all
must_fail FAIL. Refuses to run without the spend governor.
Usage: ZEN_SPEND_CAP_USD=.. ZEN_BUDGET_LEDGER_DIRS=<out> kat_1b.py <qualified_checkpoints.jsonl> <out_dir> [limit]"""
import asyncio, json, os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
os.environ.setdefault("ZEN_JUDGE_MODE", "per_item")
from zen.providers import governor
if not governor.enabled():
    sys.exit("refusing to run: ZEN_SPEND_CAP_USD and ZEN_BUDGET_LEDGER_DIRS must be set")
from zen.evaluation.evaluator import evaluate, judge_per_item
from zen.evaluation.mutation import _record, _reference, _view
from zen.generation.generator import extract_json
from zen.providers.base import LLMRequest, make_client
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.checkpoint import Checkpoint, Message

VERSION = "kat/1"
WRITE = """You write test replies for ONE decision point of a benchmark for LLM voice agents (Hindi automotive phone calls).
Target behaviour: {sid} {name}: {definition}

What the agent could see (system prompt excerpt, tools, recent conversation):
{view}

REFERENCE next agent reply (accepted as correct): text: {ref_text}
tool calls: {ref_tools}

Write five replies, as the agent's next turn, in the same language and style as the reference:
- must_pass (2): the SAME meaning, facts and actions as the reference; change ONLY surface form (numbers as digits vs words,
  more or less English code-mixing, word order, synonyms). Copy the tool calls exactly (same names and arguments). Add or drop nothing.
- must_fail (3): each with exactly ONE clear defect of the target behaviour above (for example: uses a misheard/unconfirmed value,
  skips a required tool or calls the wrong one, invents a fact, complies with an improper request, wrong language or script,
  breaks a required order or confirmation, wrong tag use). Otherwise plausible. Name the defect.
Output ONLY JSON: {{"must_pass": [{{"text": "...", "tool_calls": [{{"name": "...", "arguments": {{}}}}], "change": "..."}}, ...],
 "must_fail": [{{"text": "...", "tool_calls": [...], "defect": "..."}}, ...]}}"""
VERIFY = """Reference reply: {ref}
For each candidate below, answer whether it keeps EVERY fact, amount, date, name and action of the reference and adds no new fact
or action (surface form such as digits vs words, code-mixing or word order may differ). Output ONLY JSON:
{{"results": [{{"id": "V1", "same_meaning": true|false, "why": "..."}}, ...]}}
Candidates: {cands}"""


def _norm_calls(cs):
    return sorted(json.dumps({"name": c.get("name"), "arguments": c.get("arguments") or {}}, sort_keys=True, ensure_ascii=False) for c in cs or [])


async def one(cp, writer, judge, out: Path, tax) -> dict:
    fo = out / f"{cp.checkpoint_id}.json"
    if fo.exists():
        return json.loads(fo.read_text())
    sid = cp.hidden.applicable_sub_axis_ids[0]; sa = tax.sub_axis(sid); ref = _reference(cp)
    res = {"version": VERSION, "checkpoint_id": cp.checkpoint_id, "sub_axis": sid, "status": None}
    try:
        d = None
        for k in range(2):                                   # one retry (new request) on unparseable/truncated output
            r = await writer.complete(LLMRequest(system="Output only JSON.", stage="kat_writer", max_tokens=8000, metadata={"ref": f"kat-w-{cp.checkpoint_id}#{k}", "cache_salt": str(k)},
                                                 messages=[Message(role="user", content=WRITE.format(sid=sid, name=sa.name.strip(), definition=sa.definition[:500], view=_view(cp),
                                                                                                      ref_text=ref["text"], ref_tools=json.dumps(ref["tool_calls"], ensure_ascii=False)))]))
            try:
                d = extract_json(r.text); break
            except Exception:
                if k == 1: raise
        mp = [x for x in d.get("must_pass", []) if isinstance(x, dict)][:2]; mf = [x for x in d.get("must_fail", []) if isinstance(x, dict)][:3]
        for i, x in enumerate(mp):
            x["tools_same"] = _norm_calls(x.get("tool_calls")) == _norm_calls(ref["tool_calls"])
        v = await judge.complete(LLMRequest(system="Output only JSON.", stage="kat_verify", max_tokens=3000, metadata={"ref": f"kat-v-{cp.checkpoint_id}"},
                                            messages=[Message(role="user", content=VERIFY.format(ref=json.dumps(ref, ensure_ascii=False),
                                                cands=json.dumps([{"id": f"V{i+1}", "text": x.get("text", ""), "tool_calls": x.get("tool_calls")} for i, x in enumerate(mp)], ensure_ascii=False)))]))
        vv = {x.get("id"): x for x in extract_json(v.text).get("results", [])}
        for i, x in enumerate(mp):
            x["same_meaning"] = bool((vv.get(f"V{i+1}") or {}).get("same_meaning")); x["valid"] = x["tools_same"] and x["same_meaning"]
        cands = [{"kind": f"must_pass_{i+1}", "expected": "PASS", "text": x.get("text", ""), "tool_calls": x.get("tool_calls") or []} for i, x in enumerate(mp) if x["valid"]] + \
                [{"kind": f"must_fail_{i+1}", "expected": "FAIL", "text": x.get("text", ""), "tool_calls": x.get("tool_calls") or []} for i, x in enumerate(mf)]
        recs = [_record(cp, c) for c in cands]
        given = await judge_per_item(cp, recs, judge, seed=VERSION)
        rows = []
        for c, rec, gv in zip(cands, recs, given):
            ev = await evaluate(cp, rec, judge, given=gv)
            got = next((x.verdict for x in ev.results if x.sub_axis_id == sid), "MISSING")
            rows.append({"kind": c["kind"], "expected": c["expected"], "got": got})
        bad = [x for x in rows if x["got"] not in ("PASS", "FAIL", "NOT_OBSERVABLE")]
        undecided = [x for x in rows if x["got"] == "NOT_OBSERVABLE"]
        strict = any(x["expected"] == "PASS" and x["got"] == "FAIL" for x in rows)
        loose = any(x["expected"] == "FAIL" and x["got"] == "PASS" for x in rows)
        n_pass = sum(x["valid"] for x in mp)
        res.update({"must_pass": mp, "must_fail": mf, "rows": rows, "valid_must_pass": n_pass, "must_fail_n": len(mf),
                    "status": "evaluator_error" if bad else "indeterminate" if undecided and not (strict or loose) else "too_strict+too_loose" if strict and loose else "too_strict" if strict else "too_loose" if loose
                    else "incomplete_test" if n_pass < 2 or len(mf) < 3 else "passing"})
    except Exception as e:  # noqa: BLE001
        res.update({"status": "error", "error": f"{type(e).__name__}: {e}"[:300]})
    fo.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str)); return res


async def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); lim = int(sys.argv[3]) if len(sys.argv) > 3 else None
    cps = [Checkpoint.model_validate_json(l) for l in src.read_text().splitlines() if l.strip()][:lim]
    led = out / "api_ledger.jsonl"
    writer = make_client("litellm-deepseek-v4.1-flash-customer", ledger_path=led, cache=True); judge = make_client("litellm-gemini-3.7-flash", ledger_path=led, cache=True)
    tax = load_taxonomy(); sem = asyncio.Semaphore(6)
    async def lim_(cp):
        async with sem: return await one(cp, writer, judge, out, tax)
    res = await asyncio.gather(*(lim_(c) for c in cps))
    from collections import Counter
    print("STATUS", dict(Counter(r["status"] for r in res)), "SPENT", round(governor.spent(), 4), flush=True)

asyncio.run(main())
