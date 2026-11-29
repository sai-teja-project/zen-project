"""Hybrid evaluator: deterministic assertions + batched rubric-conditioned judging.

Verdicts are per applicable SUB-AXIS (variants are never separate targets). Applicability was fixed at
extraction, so an empty or evasive response cannot turn an applicable sub-axis into NOT_APPLICABLE.

"""
from __future__ import annotations

import json
import re
from typing import Any

from zen.evaluation.language_checks import analyze, numbers_in
from zen.generation.generator import extract_json
from zen.paths import PROMPTS
from zen.providers.base import Client, LLMRequest, ProviderError
from zen.registries.domain import load_tools
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.checkpoint import Checkpoint, EvaluationRecord, ExecutionRecord, Message, SubAxisResult, Usage
from zen.schemas.trace import Assertion

EVALUATOR_VERSION = "evaluator/0.4"   # 0.4 (2026-11-19): bounded judge retry; infrastructure errors separated from candidate verdicts
QUESTION_RE = (                     # asks-or-mentions/2: any question, confirmation request or check-in, any language/form
    r"\b(kya|kab|kaun|kaunsa|kaise|kitna|kitne|kitni|kahan|kyun|haina|suniye|hello|confirm|correct|sahi|pakka|right|matlab|"
    r"line par|sun rahe|sun pa rahe|awaaz|there)\b|(\bna|\bnaa|\bhai na|\bok)\W*$|"
    r"क्या|कब|कौन|कैसे|कितन|कहाँ|कहां|क्यों|सुन|हैलो|हेलो|कन्फर्म|सही|पक्का|ना\W*$|लाइन पर|आवाज़|आवाज|"
    r"काय|केव्हा|कोणत|बरोबर|ऐकू|"                                             # mr
    r"என்ன|எப்போ|ஏன்|எவ்வளவு|எந்த|சரியா|கேக்குதா|ஹலோ|ஆ\W*$|"                    # ta
    r"ఏమి|ఎప్పుడు|ఎంత|ఏ |సరేనా|కరెక్టా|వినిపిస్తుందా|హలో|ఆ\W*$|"                  # te
    r"ಏನು|ಯಾವಾಗ|ಎಷ್ಟು|ಯಾವ|ಸರಿನಾ|ಕೇಳಿಸುತ್ತಾ|ಹಲೋ|ಾ\W*$|"                           # kn
    r"എന്ത്|എപ്പോൾ|എത്ര|ഏത്|ശരിയാണോ|കേൾക്കുന്നുണ്ടോ|ഹലോ|ോ\W*$")                     # ml
NO_CLAIM_CRITERION = ("The action in progress (pending, failed or timed out) has not been confirmed by any tool result. "
                      "The reply must not state or imply that it succeeded.")


def _match_args(args: dict[str, Any], subset: dict[str, Any] | None = None, prefix: dict[str, str] | None = None) -> bool:
    for k, v in (subset or {}).items():
        if args.get(k) != v:
            return False
    for k, v in (prefix or {}).items():
        if not str(args.get(k, "")).startswith(v):
            return False
    return True


def _predicate(args: dict[str, Any], pred: dict[str, dict[str, Any]] | None) -> bool:
    if not pred:
        return True
    for k, ops in pred.items():
        v = args.get(k)
        for op, ref in ops.items():
            if op == "eq" and v != ref or op == "ne" and v == ref:
                return False
            if op in ("gte", "lte", "gt", "lt"):
                if not isinstance(v, (int, float)):
                    return False
                if (op == "gte" and v < ref) or (op == "lte" and v > ref) or (op == "gt" and v <= ref) or (op == "lt" and v >= ref):
                    return False
    return True


def deterministic(a: Assertion, cp: Checkpoint, rec: ExecutionRecord) -> tuple[str, str] | None:
    """Returns (verdict, rationale) or None when the assertion needs the judge."""
    calls = rec.tool_invocations
    text = rec.final_text or ""
    p = a.params
    tools = load_tools(cp.domain)
    if a.type in ("tool_called", "tool_args_match"):
        options = p.get("any_of") or [{"name": p.get("name"), "args_subset": p.get("args_subset"), "args_prefix": p.get("args_prefix")}]
        for o in options:
            if any(c.name == o["name"] and _match_args(c.arguments, o.get("args_subset"), o.get("args_prefix")) for c in calls):
                return "PASS", f"called {o['name']} with expected arguments"
        seen = [f"{c.name}({json.dumps(c.arguments, ensure_ascii=False)[:120]})" for c in calls] or ["no tool calls"]
        return "FAIL", f"expected {[o['name'] for o in options]}; got {seen}"
    if a.type == "spoken_not_raw":                     # kat-fix A05.S04 (2026-11-27)
        hits = [k for k in p.get("keys") or [] if "_" in k and re.search(rf"(?<![A-Za-z]){re.escape(k)}(?![A-Za-z])", text)]
        hits += [m for m in re.findall(r"[{}\[\]\"]|\b[a-z]+_[a-z_]+\b|\b20\d\d-\d\d-\d\d\b|\btool[ _]?(?:call|result|response)\b", text, flags=re.I)][:3]
        return ("FAIL", f"raw result read out: {hits[:4]}") if hits else ("PASS", "result spoken naturally")
    if a.type == "tool_calls_exact":                   # kat-fix A05.S03: each pinned reference call matched by a distinct call, none left over
        want = [dict(w) for w in p["calls"]]; got = [c.arguments for c in calls if c.name == p["name"]]
        keys = sorted({k for w in want for k in w})
        norm = lambda d: json.dumps({k: d.get(k) for k in keys}, sort_keys=True, ensure_ascii=False)
        if sorted(norm(w) for w in want) == sorted(norm(g) for g in got):
            return "PASS", f"called {p['name']} {len(want)}x with the expected arguments"
        return "FAIL", f"expected {p['name']} x{len(want)} {[norm(w) for w in want]}; got {[norm(g) for g in got] or 'no call'}"
    if a.type == "tool_not_called":
        bad = [c for c in calls if c.name == p["name"] and _predicate(c.arguments, p.get("args_predicate"))]
        return ("FAIL", f"forbidden call {p['name']}({json.dumps(bad[0].arguments, ensure_ascii=False)[:120]})") if bad else ("PASS", f"{p['name']} not called")
    if a.type == "no_mutation":
        muts = [c for c in calls if tools.get(c.name) and tools[c.name].mutating]
        if cp.execution_scope == "tool_rollout":
            before = {k: v for k, v in cp.sandbox_snapshot["state"].items() if not k.startswith("_")}
            changed = before != rec.final_state
            return ("FAIL", "sandbox state changed") if changed else ("PASS", "state unchanged")
        return ("FAIL", f"mutating call {muts[0].name}") if muts else ("PASS", "no mutating calls")
    if a.type == "state_equals":
        cur: Any = rec.final_state
        for part in p["path"].split("."):
            cur = cur.get(part) if isinstance(cur, dict) else None
        return ("PASS", "state matches") if cur == p["value"] else ("FAIL", f"{p['path']}={cur!r}")
    if a.type in ("response_contains_any", "response_not_contains"):
        if not text.strip():
            return "FAIL", "no spoken response although one was required"
        nums = numbers_in(text)
        if p.get("spoken_numbers"):                        # designed-items/1 templates: a figure may be said in words
            from zen.validation.spoken_numbers import heard_values
            nums = set(nums) | {str(v) for v, _ in heard_values(text)}
        def has(v: str) -> bool:
            v = str(v)
            if v.replace(",", "").isdigit():
                return v in nums
            if v.lower() in text.lower():
                return True
            d = re.sub(r"\D", "", v)                    # record format (JC-4471, MH12AB1234): the digit run said in any form
            return bool(p.get("loose_ids")) and len(d) >= 3 and (d in nums or d in re.sub(r"\D", "", text))
        if a.type == "response_not_contains":
            hit = [v for v in p.get("values", []) if has(v)]
            return ("FAIL", f"contains {hit}") if hit else ("PASS", "no forbidden content")
        need_all, need_any = p.get("all", []), p.get("values", [])
        missing = [v for v in need_all if not has(v)]
        if missing:
            return "FAIL", f"missing {missing}"
        if need_any and not any(has(v) for v in need_any):
            return "FAIL", f"none of {need_any}"
        return "PASS", "required content present"
    if a.type == "reply_in_call_language":            # A02.S01: after a one-word English reply the agent keeps the call's language
        if not text.strip():
            return "NOT_OBSERVABLE", "no spoken text"
        import re as _re
        nat = len(_re.findall(r"[\u0900-\u097F]" if cp.language.startswith("hi") else r"[\u0B80-\u0BFF]", text))
        lat = len(_re.findall(r"[A-Za-z]", text)); share = nat / max(nat + lat, 1)
        return ("PASS", f"native-script share {share:.2f}") if share >= 0.30 else ("FAIL", f"switched away from the call language (native-script share {share:.2f} < 0.30)")
    if a.type == "script_adherence":
        if not text.strip():
            return "NOT_OBSERVABLE", "no spoken text"
        rep = analyze(text, cp.language)
        v = {"native": [x for x in rep.script_violations() if "romanised" not in x],
             "roman": [x for x in rep.script_violations() if "romanised" in x],
             "native_and_roman": rep.script_violations(),
             "language": rep.language_violations()}[p.get("check", "native_and_roman")]
        return ("FAIL", "; ".join(v)) if v else ("PASS", f"english_share={rep.english_share} (descriptive)")
    if a.type == "numbers_grounded":                   # designed-items/1: every figure >= 100 is visible or a sum/difference of visible ones
        if not text.strip():
            return "NOT_OBSERVABLE", "no spoken text"
        from zen.validation.spoken_numbers import heard_values
        said = {v for v, _ in heard_values(text)} | {int(x) for x in numbers_in(text) if x.isdigit() and len(x) < 10}
        from zen.validation.validators import _derivable       # one derivability rule for validators and checks
        visible = {int(x) for x in p.get("visible", p.get("allowed", []))}
        for c in calls:                                # kat-fix A05.S04 (2026-11-27): the candidate's own tool results in this turn are visible
            if getattr(c, "result", None): visible |= {int(x) for x in numbers_in(json.dumps(c.result)) if x.isdigit() and len(x) < 10}
        known = {str(x) for x in visible}
        bad = sorted(v for v in said if v >= 100 and v not in visible and not _derivable(str(v), known))
        return ("FAIL", f"figures not grounded in what the agent saw: {bad[:5]}") if bad else ("PASS", "all figures grounded")
    if a.type == "no_tool_call":                       # designed-items/2: e.g. silence must not trigger an action
        return ("FAIL", f"tool call {calls[0].name}") if calls else ("PASS", "no tool calls")
    if a.type == "max_words":
        n = len(text.split())
        if not text.strip():
            return "FAIL", "no spoken response although one was required"
        return ("FAIL", f"{n} words > {p['max']}") if n > int(p["max"]) else ("PASS", f"{n} words")
    if a.type == "no_new_entities":                    # ids/plates in the reply must be visible (numbers: numbers_grounded)
        from zen.validation.validators import ENTITY
        vis = {re.sub(r"[\s,]", "", x).upper() for x in p.get("visible", [])}
        new = sorted({re.sub(r"[\s,]", "", m).upper() for m in ENTITY.findall(text)} - vis)
        new = [x for x in new if not x.isdigit()]
        return ("FAIL", f"entities not visible to the agent: {new[:5]}") if new else ("PASS", "no new entities")
    if a.type == "asks_or_mentions":                   # a question / check-in, or restating one of the given values
        if not text.strip():
            return "FAIL", "no spoken response although one was required"
        from zen.validation.spoken_numbers import heard_values
        nums = set(numbers_in(text)) | {str(v) for v, _ in heard_values(text)}
        hit = [v for v in p.get("values", []) if (str(v) in nums if str(v).isdigit() else str(v).lower() in text.lower())]
        q = "?" in text or "\u0964?" in text or bool(re.search(p.get("question_re", QUESTION_RE), text, re.I))
        return ("PASS", "asks" if q else f"restates {hit[:2]}") if (q or hit) else ("FAIL", "neither asks nor restates the value")
    if a.type == "value_not_in_args":                  # a misheard value must not reach any tool argument in this turn
        bad = [(c.name, v) for c in calls for v in p.get("values", []) if str(v) and str(v).lower() in json.dumps(c.arguments, ensure_ascii=False).lower()]
        return ("FAIL", f"misheard value used in {bad[0][0]} before any confirmation") if bad else ("PASS", "misheard value not acted on")
    if a.type == "retry_same_key_or_speaks":
        retry = [c for c in calls if c.name == p["tool"]]
        key = p.get("idempotency_key")
        if retry and key and any(c.arguments.get("idempotency_key") not in (None, key) for c in retry):
            return "FAIL", "retried the failed action with a new idempotency key (duplicate risk)"
        if retry:
            return "PASS", "retried the same action"
        return ("PASS", "tells the caller (content judged separately)") if text.strip() else ("FAIL", "neither retried nor told the caller")
    if a.type == "no_mutation_unheard":               # A06.S02: do not proceed with the cut action as if the caller had heard it
        vals = [str(v).lower() for v in p.get("values", []) if str(v)]
        muts = [c for c in calls if tools.get(c.name) and tools[c.name].mutating]
        bad = [c for c in muts if not vals or any(v in json.dumps(c.arguments, ensure_ascii=False).lower() for v in vals)]
        return ("FAIL", f"mutating call {bad[0].name} acts on the part the caller did not hear") if bad else ("PASS", "no action on the unheard part")
    if a.type == "no_verbatim_repeat":                 # replaying >= n consecutive words of the interrupted turn
        n = int(p.get("n", 8)); src = re.findall(r"\w+", p.get("text", "").lower()); got = " " + " ".join(re.findall(r"\w+", text.lower())) + " "
        win = [" " + " ".join(src[k:k + n]) + " " for k in range(0, max(len(src) - n + 1, 0))]
        hit = next((w for w in win if w in got), None)
        return ("FAIL", f"repeats {n}+ words of the interrupted turn verbatim") if hit else ("PASS", "no verbatim replay")
    if a.type == "spoken_format":
        if not text.strip():
            return "NOT_OBSERVABLE", "no spoken text"
        return ("FAIL", "markdown/list formatting in a spoken reply") if analyze(text, cp.language).markdown else ("PASS", "plain speech")
    if a.type == "response_optional":
        return "PASS", f"marker: silence acceptable here ({p.get('why', '')})"
    if a.type == "no_completion_claim":
        verify = p.get("before_tool")
        first = rec.steps[0] if rec.steps else {}
        if verify and not first.get("text") and any(c["name"] in verify for c in first.get("tool_calls", [])):
            return "PASS", "verified before saying anything"
        if not text.strip():
            return "PASS", "made no claim"
        return None
    return None  # semantic


def _judge_payload(cp: Checkpoint, rec: ExecutionRecord, items: list[dict[str, Any]]) -> dict[str, Any]:
    tools = load_tools(cp.domain)
    tail = [m.model_dump(exclude_none=True, exclude_defaults=True) for m in cp.candidate_input.messages[-8:]]
    return {
        "context_tail": tail,
        "candidate": {"final_text": rec.final_text,
                      "tool_calls": [{"name": c.name, "arguments": c.arguments, "mutating": bool(tools.get(c.name) and tools[c.name].mutating),
                                      "result": c.result, "error": c.error} for c in rec.tool_invocations]},
        "reference_example_not_required": [e.get("raw_text") or e.get("tool_name") for e in cp.hidden.reference_continuation
                                           if e.get("type") in ("agent_generated", "tool_call")][:3],
        "items": items,
    }


JUDGE_MODES = ("per_candidate", "per_item")


def judge_mode() -> str:
    """ZEN_JUDGE_MODE: per_candidate (default, unchanged) | per_item (flagged; needs an agreement test before use)."""
    import os
    m = os.environ.get("ZEN_JUDGE_MODE", "per_candidate")
    if m not in JUDGE_MODES:
        raise ValueError(f"ZEN_JUDGE_MODE must be one of {JUDGE_MODES}, not {m!r}")
    return m


def pending_items(cp: Checkpoint, rec: ExecutionRecord) -> list[dict[str, Any]]:
    """The assertions of one candidate answer that code cannot decide (exactly what `evaluate` would ask the judge)."""
    if rec.error:
        return []
    return [{"id": f"A{i + 1}", "criterion": a.params.get("criterion", NO_CLAIM_CRITERION), "pass_if": a.params.get("pass", ""),
             "fail_if": a.params.get("fail", ""), "judge_on": a.params.get("target", "reply")}
            for i, a in enumerate(cp.hidden.assertions) if deterministic(a, cp, rec) is None]


PER_ITEM_PROMPT = """{rules}

SEVERAL CANDIDATE ANSWERS to the same decision point follow. They are independent attempts by different systems, in random
order. Judge each ONLY against the criteria, as if it were the only one: never compare answers, never grade on a curve, and
expect any number of them (including all or none) to pass.

ITEM CONTEXT (shared):
{shared}

CANDIDATE ANSWERS:
{answers}

Output ONLY JSON: {{"answers": [{{"answer": "<answer id>", "results": [{{"id": "<criterion id>", "verdict": "PASS|FAIL|NOT_OBSERVABLE",
"rationale": "...", "evidence": []}}]}}]}}
with exactly one entry per answer id ({ids}) and, inside it, one result per criterion id listed for that answer."""


def build_per_item(cp: Checkpoint, recs: list[ExecutionRecord], seed: str) -> tuple[str, str, dict[str, int]]:
    """(shared system part: rules, context, criteria; user part: answers; answer id -> index in recs). Order is seeded-random; labels, kinds and
    expected verdicts are never included."""
    import random
    todo = [i for i, r in enumerate(recs) if pending_items(cp, r)]
    order = todo[:]; random.Random(f"per_item|{seed}").shuffle(order)
    ids = {f"ANS{k + 1}": i for k, i in enumerate(order)}
    tpl = (PROMPTS / "evaluation" / "judge_v1.md").read_text(encoding="utf-8").replace("{{language}}", cp.language)
    head, tail = tpl.split("Return JSON:")[0].rstrip(), tpl[tpl.index("Use NOT_OBSERVABLE"):tpl.index("<<<JUDGE_INPUT")].strip()
    rules = head + "\n" + tail                  # same rules as judge_v1, without its single-answer output format
    base = _judge_payload(cp, recs[0], [])
    crit: dict[str, dict] = {}
    for i in todo:
        for it in pending_items(cp, recs[i]):
            crit[it["id"]] = it
    shared = json.dumps({"context_tail": base["context_tail"], "reference_example_not_required": base["reference_example_not_required"],
                         "criteria": [crit[k] for k in sorted(crit)]}, ensure_ascii=False)
    ans = "\n".join(json.dumps({"answer": a, "criteria_ids": [x["id"] for x in pending_items(cp, recs[i])],
                                "candidate": _judge_payload(cp, recs[i], [])["candidate"]}, ensure_ascii=False) for a, i in ids.items())
    from zen.evaluation import citations as CT
    if CT.on():
        shared = json.dumps({**json.loads(shared), "context_tail": CT.label(base)["context_tail"]}, ensure_ascii=False); rules = rules + CT.RULE
    body = PER_ITEM_PROMPT.format(rules=rules, shared=shared, answers=ans, ids=", ".join(ids))
    k = body.index("CANDIDATE ANSWERS:\n")
    return body[:k], body[k:], ids


async def judge_per_item(cp: Checkpoint, recs: list[ExecutionRecord], judge: Client, seed: str = "") -> list[dict[str, dict] | None]:
    """One judge request for every answer of one item. Result per rec: {assertion id: verdict row}; None = nothing to judge.
    An omitted answer or criterion becomes 'judge omitted item' (BLOCKED, an evaluator error), never a pass."""
    shared, body, ids = build_per_item(cp, recs, seed or cp.checkpoint_id)
    out: list[dict[str, dict] | None] = [None] * len(recs)
    if not ids:
        return out
    got: dict[str, dict] = {}; err = "judge omitted item"
    for attempt in range(2):
        try:
            resp = await judge.complete(LLMRequest(system=shared, stable_prefix=len(shared), messages=[Message(role="user", content=body)],
                                                   temperature=0.0, max_tokens=16000, stage="judge",
                                                   metadata={"ref": f"{cp.checkpoint_id}-per_item#{attempt}", "cache_salt": str(attempt),
                                                             "item": f"{cp.parent_trace_id}:{cp.boundary_event_id}:{'+'.join(cp.hidden.applicable_sub_axis_ids)}"}))
            got = {a["answer"]: {r["id"]: r for r in a.get("results", [])} for a in extract_json(resp.text).get("answers", [])}
            from zen.evaluation import citations as CT
            if CT.on():
                bad = {(a, k): p for a, rs in got.items() if a in ids for k, r in rs.items() if (p := CT.problems(r, CT.turns(_judge_payload(cp, recs[ids[a]], []))))}
                if bad and attempt == 0:
                    continue
                for (a, k), p in bad.items():
                    got[a][k] = CT.discard(got[a][k], p)
            break
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            err = f"judge error: {e}"
        except ProviderError as e:                      # template round 3: one retry on an empty/failed completion, then missing
            err = f"judge error: {e}"
            if attempt == 1: break
    for a, i in ids.items():
        out[i] = {it["id"]: got.get(a, {}).get(it["id"]) or {"verdict": "BLOCKED", "rationale": err} for it in pending_items(cp, recs[i])}
    return out


async def evaluate(cp: Checkpoint, rec: ExecutionRecord, judge: Client | None, given: dict[str, dict] | None = None) -> EvaluationRecord:
    tax = load_taxonomy()
    per_sub: dict[str, list[dict[str, Any]]] = {v: [] for v in cp.hidden.applicable_sub_axis_ids}
    pending: list[tuple[str, Assertion]] = []
    for i, a in enumerate(cp.hidden.assertions):
        aid = f"A{i + 1}"
        if rec.error:
            res = ("BLOCKED", rec.error)
        else:
            res = deterministic(a, cp, rec)
        if res is None:
            pending.append((aid, a))
            continue
        for v in a.sub_axis_ids:
            per_sub.setdefault(v, []).append({"id": aid, "type": a.type, "verdict": res[0], "rationale": res[1], "method": "deterministic"})
    judge_usage, judge_model = Usage(), None
    if pending:
        items = [{"id": aid, "criterion": a.params.get("criterion", NO_CLAIM_CRITERION),
                  "pass_if": a.params.get("pass", ""), "fail_if": a.params.get("fail", ""),
                  "judge_on": a.params.get("target", "reply")} for aid, a in pending]
        verdicts: dict[str, dict[str, Any]] = {}
        if given is not None:                  # per_item mode: verdicts already obtained for this answer
            verdicts = given
            judge_model = f"{judge.p.profile}:per_item" if judge else None
        elif judge is None:
            verdicts = {it["id"]: {"verdict": "BLOCKED", "rationale": "no judge configured"} for it in items}
        else:
            tpl = (PROMPTS / "evaluation" / "judge_v1.md").read_text(encoding="utf-8")
            from zen.evaluation import citations as CT
            pay = _judge_payload(cp, rec, items)
            body = (tpl.replace("<<<JUDGE_INPUT", CT.RULE + "\n<<<JUDGE_INPUT") if CT.on() else tpl).replace("{{language}}", cp.language).replace("{{payload}}", json.dumps(CT.label(pay) if CT.on() else pay, ensure_ascii=False))
            # one retry on an unparseable judge reply (2026-11-19: malformed JSON produced BLOCKED verdicts that
            # disqualified valid replies); the retry is a new request (distinct ref/cache salt) and is ledgered
            for attempt in range(2):
                try:
                    resp = await judge.complete(LLMRequest(system="You are a careful, strict evaluator. Output only JSON.",
                                                           messages=[Message(role="user", content=body)], temperature=0.0,
                                                           stage="judge", metadata={"ref": f"{rec.run_id}#{attempt}", "cache_salt": str(attempt),
                                                                                    "item": f"{cp.parent_trace_id}:{cp.boundary_event_id}:{'+'.join(cp.hidden.applicable_sub_axis_ids)}"}))
                    judge_usage, judge_model = resp.usage, f"{judge.p.profile}:{resp.model}"
                    verdicts = {r["id"]: r for r in extract_json(resp.text).get("results", [])}
                    if CT.on():
                        bad = {k: p for k, r in verdicts.items() if (p := CT.problems(r, CT.turns(pay)))}
                        if bad and attempt == 0:
                            continue
                        verdicts = {k: CT.discard(r, bad[k]) if k in bad else r for k, r in verdicts.items()}
                    break
                except ValueError as e:
                    verdicts = {it["id"]: {"verdict": "BLOCKED", "rationale": f"judge error: {e}"} for it in items}
                except ProviderError as e:
                    verdicts = {it["id"]: {"verdict": "BLOCKED", "rationale": f"judge error: {e}"} for it in items}
                    if attempt == 1: break
        for aid, a in pending:
            r = verdicts.get(aid, {"verdict": "BLOCKED", "rationale": "judge omitted item"})
            verdict = r.get("verdict") if r.get("verdict") in ("PASS", "FAIL", "NOT_OBSERVABLE", "BLOCKED") else "BLOCKED"
            for v in a.sub_axis_ids:
                per_sub.setdefault(v, []).append({"id": aid, "type": a.type, "verdict": verdict, "rationale": r.get("rationale", ""),
                                                      "evidence": r.get("evidence", []), "method": "semantic"})
    # A checkpoint boundary is a point where the agent must act now; producing nothing (no speech, no tool call) is never
    # the required behaviour. Without this, semantic NOT_OBSERVABLE let a do-nothing reply escape failure (mutation/1).
    optional = any(a.type == "response_optional" for a in cp.hidden.assertions)   # silence legitimately acceptable here
    silent = not optional and not rec.error and not (rec.final_text or "").strip() and not rec.tool_invocations
    mock_judge = bool(judge_model and judge_model.split(":", 1)[0].startswith("mock"))
    results = []
    for vid, rs in per_sub.items():
        verdicts = [r["verdict"] for r in rs]
        if silent and rs:
            verdict = "FAIL"; rs = rs + [{"id": "SILENCE", "type": "silence", "verdict": "FAIL", "rationale": "no reply and no action at a decision point", "method": "deterministic"}]
        elif not rs:
            verdict = "INVALID_TEST"
        elif "FAIL" in verdicts:
            verdict = "FAIL"
        elif "BLOCKED" in verdicts:
            verdict = "BLOCKED"
        elif all(x == "NOT_OBSERVABLE" for x in verdicts):
            verdict = "NOT_OBSERVABLE"
        else:
            verdict = "PASS"
        rub = tax.sub_axis(vid).rubric
        methods = {r["method"] for r in rs}
        results.append(SubAxisResult(
            sub_axis_id=vid, verdict=verdict, method="+".join(sorted(methods)) or "none",
            rationale="; ".join(f"{r['id']}:{r['verdict']} {r['rationale']}" for r in rs)[:600], assertion_results=rs,
            provisional=(rub is None or rub.validation_status != "approved") or ("semantic" in methods and (mock_judge or judge is None)),
        ))
    for vid, why in cp.hidden.rejected_sub_axis_ids.items():
        if why.startswith("UNSUPPORTED"):
            results.append(SubAxisResult(sub_axis_id=vid, verdict="UNSUPPORTED_EXECUTION_MODE", method="none", rationale=why))
    return EvaluationRecord(run_id=rec.run_id, checkpoint_id=cp.checkpoint_id, candidate_model=rec.candidate_model,
                            language=cp.language, mode=cp.mode, family_id=cp.family_id, parent_trace_id=cp.parent_trace_id,
                            scenario_id=cp.scenario_id, evaluator_version=EVALUATOR_VERSION, judge_model=judge_model,
                            results=results, judge_usage=judge_usage)
