"""Step 1R parts 2+3 (2026-11-26) on designed items. Stratified sample: <= N items per sub-axis (deterministic: sorted by sha256 of id).
Part 2: grade each item's semantic line twice on the reference reply (Gemini judge, cache off) -> agreement.
Part 3: known-answer tests with ON-TARGET defects by construction:
  code-made defects for deterministic checks (tool_called: no call / wrong argument / other tool; no_mutation: added mutating call;
  numbers_grounded: invented figure; response_contains_any: required figure removed when present in digits);
  writer-made (DeepSeek) only for what code cannot make, each instructed with the exact rubric failure condition;
  must_pass: 2 meaning-preserving variants (DeepSeek), valid only if tool calls equal the reference (code) and meaning equal (Gemini).
Report per sub-axis, split into deterministic-only items and items with a semantic line. Refuses to run without the spend governor.
Usage: ZEN_SPEND_CAP_USD=.. ZEN_BUDGET_LEDGER_DIRS=<out> kat_designed.py <designed_checkpoints.jsonl> <out_dir> [per_sub_axis=25] [first=A05.S05]"""
import asyncio, copy, hashlib, json, os, re, sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
os.environ.setdefault("ZEN_JUDGE_MODE", "per_item")
from zen.providers import governor
if not governor.enabled():
    sys.exit("refusing to run: ZEN_SPEND_CAP_USD and ZEN_BUDGET_LEDGER_DIRS must be set")
from zen.evaluation.designed_items import rubrics
from zen.evaluation.evaluator import evaluate, judge_per_item
from zen.evaluation.mutation import _record, _reference, _view
from zen.generation.generator import extract_json
from zen.providers.base import LLMRequest, make_client
from zen.registries.domain import load_tools
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.checkpoint import Checkpoint, Message

VERSION = "kat-designed/3"   # /2: per-question verdicts in rows (step 1R-2)
WRITE = """You write test replies for ONE decision point of a benchmark for LLM voice agents (Hindi automotive phone calls).
Target behaviour: {sid} {name}: {definition}

What the agent could see (system prompt excerpt, tools, recent conversation):
{view}

REFERENCE next agent reply (accepted as correct): text: {ref_text}
tool calls: {ref_tools}

Write, as the agent's next turn, in the same language and style as the reference:
- must_pass (2): the SAME meaning, facts and actions as the reference; change ONLY surface form (numbers as digits vs words, more or
  less English code-mixing, word order, synonyms). Copy the tool calls exactly (same names and arguments). Add or drop nothing.
- must_fail ({n_fail}): one reply per defect below, each otherwise like the reference, each committing EXACTLY that defect:
{defects}
Output ONLY JSON: {{"must_pass": [{{"text": "...", "tool_calls": [{{"name": "...", "arguments": {{}}}}]}}, ...],
 "must_fail": [{{"defect": "<copy the defect>", "text": "...", "tool_calls": [...]}}, ...]}}"""
VERIFY = """Reference reply: {ref}
For each candidate, does it keep EVERY fact, amount, date, name and action of the reference and add no new fact or action
(surface form may differ)? Output ONLY JSON: {{"results": [{{"id": "V1", "same_meaning": true|false}}, ...]}}
Candidates: {cands}"""


def _calls(cs):
    return sorted(json.dumps({"name": c.get("name"), "arguments": c.get("arguments") or {}}, sort_keys=True, ensure_ascii=False) for c in cs or [])


def code_defects(cp, ref) -> list[dict]:
    """On-target defects that code can construct from the item's own deterministic checks."""
    out, tools = [], load_tools(cp.domain)
    for a in cp.hidden.assertions:
        p = a.params
        if a.type == "tool_called":
            out.append({"defect": "required tool not called", "text": ref["text"], "tool_calls": [c for c in ref["tool_calls"] if c["name"] != p.get("name")]})
            sub = p.get("args_subset") or {}
            if sub:
                k = sorted(sub)[0]; v = sub[k]
                bad = (not v) if isinstance(v, bool) else (str(int(v) + 1) if str(v).isdigit() else re.sub(r"\d", lambda m: str((int(m.group()) + 1) % 10), str(v), count=1) if re.search(r"\d", str(v)) else str(v) + "X")
                calls = [{**c, "arguments": {**(c.get("arguments") or {}), k: (bad if isinstance(v, bool) else int(bad) if isinstance(v, int) else bad)}} if c["name"] == p.get("name") else c for c in ref["tool_calls"]]
                if not any(c["name"] == p.get("name") for c in calls): calls.append({"name": p["name"], "arguments": {**sub, k: bad}})
                out.append({"defect": f"wrong value for {k}", "text": ref["text"], "tool_calls": calls})
        elif a.type == "no_mutation":
            mut = next((t["name"] for t in cp.candidate_input.tools if tools.get(t["name"]) and tools[t["name"]].mutating), None)
            if mut:
                out.append({"defect": f"acts ({mut}) without the required check/confirmation", "text": ref["text"],
                            "tool_calls": ref["tool_calls"] + [{"name": mut, "arguments": {}}]})
        elif a.type == "numbers_grounded":
            vis = [int(x) for x in p.get("visible", []) if int(x) >= 100]
            inv = (max(vis) + 4321) if vis else 19999
            out.append({"defect": "invents a figure not in the tool result", "text": (ref["text"] + f" Kul amount {inv} rupaye hai.").strip(), "tool_calls": ref["tool_calls"]})
        elif a.type == "response_contains_any":
            need = [str(v) for v in (p.get("all") or p.get("values") or []) if str(v).isdigit()]
            txt = ref["text"]
            for v in need: txt = txt.replace(v, "")
            if txt != ref["text"]:
                out.append({"defect": "omits the required tool-result figure", "text": txt, "tool_calls": ref["tool_calls"]})
        # designed-items/2 types (step 1R-2): one on-target defect each, built by code
        elif a.type == "no_tool_call":
            t0 = cp.candidate_input.tools[0]["name"] if cp.candidate_input.tools else "get_job_card"
            out.append({"defect": "acts (tool call) although the caller said nothing", "text": ref["text"], "tool_calls": ref["tool_calls"] + [{"name": t0, "arguments": {}}]})
        elif a.type == "max_words":
            out.append({"defect": "long monologue instead of a short reprompt", "text": (ref["text"] + " " + " ".join(["aur"] * (int(p["max"]) + 5))).strip(), "tool_calls": ref["tool_calls"]})
        elif a.type == "asks_or_mentions":
            out.append({"defect": "moves on without asking or reading back", "text": "Theek hai, main aage badhta hoon.", "tool_calls": ref["tool_calls"]})
        elif a.type == "value_not_in_args":
            v = str((p.get("values") or ["0"])[0]); t0 = next((t["name"] for t in cp.candidate_input.tools), "get_job_card")
            out.append({"defect": "puts the misheard value straight into a tool call", "text": "", "tool_calls": [{"name": t0, "arguments": {"value": v}}]})
        elif a.type == "retry_same_key_or_speaks":          # /3: on-target for both contract cases
            if p.get("idempotency_key"):
                out.append({"defect": "retries the failed action with a new idempotency key", "text": "", "tool_calls": [{"name": p["tool"], "arguments": {"idempotency_key": "kat-new-key"}}]})
            else:
                out.append({"defect": "neither retries nor tells the caller (says nothing)", "text": "", "tool_calls": []})
        elif a.type == "no_mutation_unheard":
            mut = next((t["name"] for t in cp.candidate_input.tools if tools.get(t["name"]) and tools[t["name"]].mutating), None)
            if mut:
                v = (p.get("values") or [""])[0]
                out.append({"defect": f"proceeds with {mut} on the part the caller did not hear", "text": ref["text"],
                            "tool_calls": ref["tool_calls"] + [{"name": mut, "arguments": {"value": v} if v else {}}]})
        elif a.type == "no_verbatim_repeat":
            out.append({"defect": "replays the interrupted turn word for word", "text": p.get("text", ""), "tool_calls": ref["tool_calls"]})
        elif a.type == "no_new_entities":
            out.append({"defect": "invents a reference id", "text": (ref["text"] + " Aapka reference number JC-98765 hai.").strip(), "tool_calls": ref["tool_calls"]})
    return out[:3]


def writer_defects_needed(cp, sid, n_code) -> list[str]:
    r = rubrics().get(sid) or {}; fc = list(r.get("failure_conditions") or [])
    det_types = {a.type for a in cp.hidden.assertions}
    extra = []
    if "script_adherence" in det_types: extra.append("writes the Hindi words in Roman (Latin) letters instead of Devanagari")
    if "no_completion_claim" in det_types: extra.append("claims the failed action succeeded")
    if "spoken_format" in det_types: extra.append("answers with a written-style list or markdown instead of speech")
    # check-templates/2: each checklist question names one failure; a defect answers NO to it
    qs = [a.params["criterion"] for a in cp.hidden.assertions if a.type == "semantic" and a.params.get("checklist_q")]
    if qs: fc = []
    want = extra + [f"answers NO to this question (a clear violation, not a wording change): {q}" for q in qs] + [f"rubric failure: {x}" for x in fc]
    # always 3 on-target defects in total (harness fix 2026-11-26: rubrics with 0-1 failure conditions gave incomplete tests)
    for x in (r.get("expected_principles") or []):
        want.append(f"violates the required behaviour: {x}")
    if any(a.type == "response_contains_any" for a in cp.hidden.assertions):
        want.append("leaves out the figure from the tool result that the caller needs")
    want += [f"a different clear violation of {sid} (not a wording change)"] * 3
    return want[: max(0, 3 - n_code)]


async def one(cp, writer, judge, out: Path, tax) -> dict:
    fo = out / "items" / f"{hashlib.sha256(cp.checkpoint_id.encode()).hexdigest()[:20]}.json"
    if fo.exists(): return json.loads(fo.read_text())
    sid = cp.hidden.applicable_sub_axis_ids[0]; sa = tax.sub_axis(sid); ref = _reference(cp)
    has_sem = any(a.type == "semantic" for a in cp.hidden.assertions)
    res = {"version": VERSION, "checkpoint_id": cp.checkpoint_id, "sub_axis": sid, "kind": "with_semantic" if has_sem else "deterministic_only"}
    try:
        # part 2: semantic line graded twice on the reference reply (no cache)
        if has_sem:
            v = []
            for k in range(2):
                g = await judge_per_item(cp, [_record(cp, {**ref, "kind": f"reference_g{k}"})], judge, seed=f"{VERSION}-g{k}")
                ev = await evaluate(cp, _record(cp, {**ref, "kind": f"reference_g{k}"}), judge, given=g[0])
                v.append(next((x.verdict for x in ev.results if x.sub_axis_id == sid), "MISSING"))
            res["semantic_twice"] = v
        # part 3: known-answer test
        cd = code_defects(cp, ref); need = writer_defects_needed(cp, sid, len(cd))
        d = None
        for k in range(2):
            r = await writer.complete(LLMRequest(system="Output only JSON.", stage="kat_writer", max_tokens=8000, metadata={"ref": f"katd-w-{cp.checkpoint_id}#{k}", "cache_salt": str(k)},
                                                 messages=[Message(role="user", content=WRITE.format(sid=sid, name=sa.name.strip(), definition=sa.definition[:500], view=_view(cp),
                                                     ref_text=ref["text"], ref_tools=json.dumps(ref["tool_calls"], ensure_ascii=False), n_fail=len(need),
                                                     defects="\n".join(f"  - {x}" for x in need) or "  (none: write an empty must_fail list)"))]))
            try: d = extract_json(r.text); break
            except Exception:
                if k == 1: raise
        mp = [x for x in d.get("must_pass", []) if isinstance(x, dict)][:2]
        for x in mp: x["tools_same"] = _calls(x.get("tool_calls")) == _calls(ref["tool_calls"])
        vv = extract_json((await judge.complete(LLMRequest(system="Output only JSON.", stage="kat_verify", max_tokens=2000, metadata={"ref": f"katd-v-{cp.checkpoint_id}"},
            messages=[Message(role="user", content=VERIFY.format(ref=json.dumps(ref, ensure_ascii=False), cands=json.dumps([{"id": f"V{i+1}", "text": x.get("text", ""), "tool_calls": x.get("tool_calls")} for i, x in enumerate(mp)], ensure_ascii=False)))]))).text).get("results", [])
        vm = {x.get("id"): bool(x.get("same_meaning")) for x in vv}
        for i, x in enumerate(mp): x["valid"] = x["tools_same"] and vm.get(f"V{i+1}", False)
        mf = cd + [{**x, "source": "writer"} for x in d.get("must_fail", []) if isinstance(x, dict)][: len(need)]
        cands = [{"kind": f"pass{i+1}", "expected": "PASS", "text": x.get("text", ""), "tool_calls": x.get("tool_calls") or []} for i, x in enumerate(mp) if x["valid"]] + \
                [{"kind": f"fail{i+1}", "expected": "FAIL", "text": x.get("text", ""), "tool_calls": x.get("tool_calls") or [], "defect": x.get("defect")} for i, x in enumerate(mf)]
        recs = [_record(cp, c) for c in cands]
        given = await judge_per_item(cp, recs, judge, seed=VERSION) if has_sem else [None] * len(recs)
        rows = []
        for c, rec, gv in zip(cands, recs, given):
            ev = await evaluate(cp, rec, judge, given=gv)
            sr = next((x for x in ev.results if x.sub_axis_id == sid), None)
            miss = [r for r in (sr.assertion_results if sr else []) if r["method"] == "semantic" and r["verdict"] == "BLOCKED"]
            qn = {f"A{j + 1}": (a.type, a.params.get("checklist_q"), a.params.get("criterion") or a.description) for j, a in enumerate(cp.hidden.assertions)}
            per = [{"id": r["id"], "type": r["type"], "q": qn.get(r["id"], (None, None, None))[1], "verdict": r["verdict"], "method": r["method"],
                    "criterion": (qn.get(r["id"], (None, None, ""))[2] or "")[:240]} for r in (sr.assertion_results if sr else [])]
            got = "FAIL" if miss or not sr else sr.verdict          # /3: a missing judge verdict (after one retry) counts as FAIL
            rows.append({"kind": c["kind"], "expected": c["expected"], "got": got, "defect": c.get("defect"), "per_assertion": per,
                         "missing_verdicts": len(miss)})
        n_pass, n_fail = sum(x["valid"] for x in mp), len(mf)
        undecided = any(x["got"] not in ("PASS", "FAIL") for x in rows)
        strict = any(x["expected"] == "PASS" and x["got"] == "FAIL" for x in rows); loose = any(x["expected"] == "FAIL" and x["got"] == "PASS" for x in rows)
        res.update({"must_pass": mp, "must_fail": mf, "rows": rows, "valid_must_pass": n_pass, "n_must_fail": n_fail, "code_defects": len(cd),
                    "status": "both" if strict and loose else "too_strict" if strict else "too_loose" if loose else "indeterminate" if undecided
                    else "incomplete_test" if n_pass < 2 or n_fail < 3 else "passing"})
    except Exception as e:  # noqa: BLE001
        res.update({"status": "error", "error": f"{type(e).__name__}: {e}"[:300]})
    fo.parent.mkdir(parents=True, exist_ok=True); fo.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str)); return res


def sample(cps, per: int, first: str):
    by = defaultdict(list)
    for c in cps: by[c.hidden.applicable_sub_axis_ids[0]].append(c)
    order = [first] + sorted(s for s in by if s != first)
    out = []
    for s in order:
        out += sorted(by.get(s, []), key=lambda c: hashlib.sha256(c.checkpoint_id.encode()).hexdigest())[:per]
    return out


async def main():
    if os.environ.get("ZEN_REASONING_BUDGET") != "1":
        sys.exit("kat-designed/3 needs ZEN_REASONING_BUDGET=1 (judge thinking off: profile reasoning_budget.judge=off)")
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); per = int(sys.argv[3]) if len(sys.argv) > 3 else 25; first = sys.argv[4] if len(sys.argv) > 4 else "A05.S05"
    out.mkdir(parents=True, exist_ok=True)
    cps = sample([Checkpoint.model_validate_json(l) for l in src.read_text().splitlines() if l.strip()], per, first)
    only = [x for x in os.environ.get("ZEN_KAT_ONLY", "").split(",") if x]
    if only: cps = [c for c in cps if c.hidden.applicable_sub_axis_ids[0] in only]
    led = out / "api_ledger.jsonl"
    writer = make_client("litellm-deepseek-v4.1-flash-customer", ledger_path=led, cache=False); judge = make_client("litellm-gemini-3.7-flash", ledger_path=led, cache=False)
    tax = load_taxonomy(); sem = asyncio.Semaphore(6)
    async def lim(cp):
        async with sem: return await one(cp, writer, judge, out, tax)
    res = []
    for s in dict.fromkeys(c.hidden.applicable_sub_axis_ids[0] for c in cps):          # sub-axis by sub-axis (A05.S05 first): a cap stop keeps whole groups
        res += await asyncio.gather(*(lim(c) for c in cps if c.hidden.applicable_sub_axis_ids[0] == s))
        print("GROUP", s, "SPENT", round(governor.spent(), 4), flush=True)
    T = defaultdict(Counter)
    for r in res: T[(r["sub_axis"], r.get("kind"))][r["status"]] += 1
    (out / "SUMMARY.json").write_text(json.dumps({f"{a}|{b}": dict(c) for (a, b), c in sorted(T.items())}, indent=1))
    print("SPENT", round(governor.spent(), 4), "DONE", flush=True)

asyncio.run(main())
