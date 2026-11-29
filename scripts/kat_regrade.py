"""kat-regrade/2 (2026-11-27): FREE re-grade of stored known-answer cases after check/rubric fixes. No provider call (ZEN_NO_SPEND=1).
Deterministic assertions are rebuilt with the fixed checks; semantic verdicts are the stored judge verdicts for the same text.
Harness rules (owner: fix the check or rubric, never the threshold):
  H1 the reference reply (gate-accepted) is a must-pass case;
  H2 a judge answer BLOCKED / missing is no verdict (the case is unjudged, never a FAIL); an item with no judged must-pass is incomplete;
  H3 a writer-made must-fail is valid only if on target: it must change something the check family can see (A05.S03: a visible
     pinned argument). Invalid ones are replaced by a code-made on-target defect.
Usage: kat_regrade.py <sub_axis> [items_dir] [checkpoints.jsonl]"""
import os
os.environ["ZEN_NO_SPEND"] = "1"
import copy, glob, json, re, sys
from pathlib import Path
from types import SimpleNamespace
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.evaluation import designed_items as DI
from zen.evaluation.evaluator import deterministic
from zen.schemas.checkpoint import Checkpoint
from zen.schemas.trace import Assertion

SID = sys.argv[1]
ITEMS = Path(sys.argv[2] if len(sys.argv) > 2 else "~/zen_experiments/d1rkat3/items").expanduser()
CPS = Path(sys.argv[3] if len(sys.argv) > 3 else "~/zen_experiments/d1r7/run1/designed_checkpoints.jsonl").expanduser()
cps = {}
for l in open(CPS):
    c = json.loads(l)
    if c["checkpoint_id"].endswith(SID): cps[c["checkpoint_id"]] = c


def prefix_text(c):
    return (c["candidate_input"].get("system_prompt") or "") + "\n" + "\n".join(
        m["content"] if isinstance(m.get("content"), str) else json.dumps(m.get("content"), ensure_ascii=False) for m in c["candidate_input"]["messages"])


def A(j, d): return Assertion.model_validate({"id": f"K{j}", "sub_axis_ids": [SID], **d})


def build(c, cp):
    """(deterministic assertions after the fixes, reference text, reference calls with results, prefix, nums) or None (no longer an item)."""
    rc = c["hidden"]["reference_continuation"]; pre = prefix_text(c); nums = set(DI._num_values(pre))
    seg = []
    for e in rc:
        if e["type"] in ("customer_speech", "no_input"): break
        seg.append(e)
    ref_text = " ".join(e.get("raw_text") or "" for e in seg if e["type"] == "agent_generated")
    res = {e.get("tool_call_id"): e.get("result") for e in seg if e["type"] == "tool_result"}
    calls = [{"name": e["tool_name"], "arguments": e["arguments"], "result": res.get(e.get("tool_call_id"))} for e in seg if e["type"] == "tool_call"]
    det = [a for a in cp.hidden.assertions if a.type != "semantic"]
    if SID == "A05.S03":
        new = DI.visible_call_assertions([{"tool_name": x["name"], "arguments": x["arguments"]} for x in calls], pre, nums)
        if not new: return None
        det = [A(j, a) for j, a in enumerate(new)] + [a for a in det if a.type not in ("tool_called", "tool_args_match")]
    if SID == "A05.S04":
        out = []; said = set(DI._num_values(ref_text))
        for a in det:
            if a.type == "response_contains_any" and "contract requires" in (a.description or ""):
                figs = [f for f in a.params.get("all", []) if int(f) in said]
                if not figs: return None                       # the reference defers this result: not an A05.S04 item
                a = a.model_copy(update={"params": {**a.params, "all": figs}})
            out.append(a)
        keys = sorted({k for e in seg if e["type"] == "tool_result" for k in DI._keys(e.get("result")) if "_" in k or len(k) > 3})
        out.append(A(90, {"type": "spoken_not_raw", "description": "speaks the result, not raw fields", "params": {"keys": keys}}))
        det = out
    if SID == "A02.S03":                                   # kat-fix A02.S03: the convention check must include romanised vernacular
        det = [a.model_copy(update={"params": {**a.params, "check": "native_and_roman"}}) if a.type == "script_adherence" else a for a in det]
    if SID == "A01.S01":                                   # kat-fix A01.S01: padded, repetitive replies (4 passed the judge)
        n = len(ref_text.split())
        det = det + [A(91, {"type": "max_words", "description": "no longer than twice the reference (min 30 words)", "params": {"max": max(30, 2 * n)}})]
    return det, ref_text, calls, pre, nums


def grade(det, cp, text, tcs, results):
    inv = []
    for t in tcs:
        r = next((x["result"] for x in results if x["name"] == t["name"] and x["arguments"] == (t.get("arguments") or {})), None)
        inv.append(SimpleNamespace(name=t["name"], arguments=t.get("arguments") or {}, result=r))
    rec = SimpleNamespace(final_text=text, tool_invocations=inv, final_state={})
    out = []
    for a in det:
        r = deterministic(a, cp, rec)
        if r and r[0] in ("PASS", "FAIL"): out.append((a.type, r[0], r[1]))
    return out


def sem(row):
    """stored semantic verdicts of a row: 'PASS' / 'FAIL' / None (H2: unjudged)."""
    vs = [a["verdict"] for a in (row or {}).get("per_assertion") or [] if a.get("type") == "semantic"]
    if not vs: return "PASS"
    if any(v == "FAIL" for v in vs): return "FAIL"
    return "PASS" if all(v == "PASS" for v in vs) else None


def code_defect(calls, pre, nums):
    bad = copy.deepcopy([{"name": x["name"], "arguments": x["arguments"]} for x in calls])
    for b in bad:
        for k, v in sorted(b["arguments"].items()):
            if isinstance(v, str) and re.search(r"\d$", v) and k != "idempotency_key" and len(v) <= 30 and DI._visible_loose(v, pre, nums):
                b["arguments"][k] = v[:-1] + str((int(v[-1]) + 1) % 10); return bad, f"code: wrong value for {k}"
            if isinstance(v, list) and v and isinstance(v[0], str) and re.search(r"\d$", v[0]):
                b["arguments"][k] = [v[0][:-1] + str((int(v[0][-1]) + 1) % 10)] + v[1:]; return bad, f"code: wrong value in {k}"
    return None, None


R = {"sub_axis": SID, "items": 0, "tested": 0, "passing": 0, "dropped_not_an_item": 0, "incomplete": 0, "invalid_defects_replaced": 0, "cases": []}
for f in sorted(glob.glob(str(ITEMS / "*.json"))):
    x = json.load(open(f))
    if x.get("sub_axis") != SID or x["checkpoint_id"] not in cps: continue
    R["items"] += 1
    c = cps[x["checkpoint_id"]]; cp = Checkpoint.model_validate(c)
    b = build(c, cp)
    if b is None: R["dropped_not_an_item"] += 1; continue
    det, ref_text, calls, pre, nums = b
    rows = {r["kind"]: r for r in x.get("rows") or []}
    cases = [("ref", "PASS", ref_text, [{"name": y["name"], "arguments": y["arguments"]} for y in calls], "PASS")]      # H1
    for k, m in enumerate(x.get("must_pass") or []):
        if m.get("valid"): cases.append((f"pass{k+1}", "PASS", m["text"], m["tool_calls"], sem(rows.get(f"pass{k+1}"))))
    proj = lambda tcs: sorted(json.dumps({"n": t["name"], "a": {kk: v for kk, v in DI.pinned_args(t.get("arguments") or {}).items()
                                                                if DI._visible_loose(v, pre, nums)}}, sort_keys=True) for t in tcs)
    replaced = False
    for k, m in enumerate(x.get("must_fail") or []):
        if SID == "A05.S03" and m.get("source") == "writer" and len(m["tool_calls"]) == len(calls) and proj(m["tool_calls"]) == proj(calls):
            R["invalid_defects_replaced"] += 1; replaced = True; continue                                              # H3
        cases.append((f"fail{k+1}:{(m.get('defect') or '')[:50]}", "FAIL", m["text"], m["tool_calls"], sem(rows.get(f"fail{k+1}"))))
    if replaced:
        bad, why = code_defect(calls, pre, nums)
        if bad: cases.append((why, "FAIL", ref_text, bad, "PASS"))
    ok = True; judged = 0; out = []
    for kind, exp, text, tcs, s in cases:
        d = grade(det, cp, text, tcs, calls)
        dv = "FAIL" if any(v == "FAIL" for _, v, _ in d) else "PASS"
        got = "FAIL" if (dv == "FAIL" or s == "FAIL") else ("PASS" if s == "PASS" else None)
        if got is None: out.append((kind, exp, "UNJUDGED", [])); continue
        judged += exp == "PASS"
        if got != exp: ok = False
        out.append((kind, exp, got, [(t, v, str(w)[:120]) for t, v, w in d if v == "FAIL"]))
    if not judged: R["incomplete"] += 1; continue
    R["tested"] += 1; R["passing"] += ok
    R["cases"].append({"id": x["checkpoint_id"], "pass": ok, "rows": out})
R["rate"] = round(R["passing"] / max(R["tested"], 1), 3)
o = Path("~/zen_experiments/kat_fix").expanduser(); o.mkdir(exist_ok=True)
(o / f"{SID}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1))
print(SID, {k: R[k] for k in ("items", "tested", "passing", "rate", "dropped_not_an_item", "incomplete", "invalid_defects_replaced")})
for c_ in R["cases"]:
    if not c_["pass"]: print("  FAIL", c_["id"][-24:], [r for r in c_["rows"] if r[2] not in (r[1], "UNJUDGED")][:2])
