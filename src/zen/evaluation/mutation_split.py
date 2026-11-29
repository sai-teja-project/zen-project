"""mutation-split/1 (2026-11-24, flag ZEN_MUTATION_MODE=split; default "single" unchanged). For all items of one trace family:
programmatic mutants (code, free), ONE distractor request (Gemini Flash, low reasoning) and ONE valid-variant request (Sonnet).
Two disjoint sets per item: A for the first test, B held out for the retest after an assertion repair. The judge never sees labels.
Valid-variant writer (Claude) and judge (Gemini) stay in different families."""
from __future__ import annotations

import json
import os
from typing import Any

VERSION = "mutation-split/1"
FAMILY: dict[str, dict[str, list[dict]]] = {}          # item key -> {"A": [...], "B": [...]}

COMMON = """You stress-test evaluation checkpoints of a benchmark for LLM voice agents ({language}, Indian automotive business). Every
checkpoint is one decision point of the same phone call. You see what the candidate agent sees and the intended behaviour, not the
scoring rules. Write replies exactly as an agent at that point could produce them: spoken text in {language} (Hindi in Devanagari,
usual English words in Latin) and/or tool calls with full arguments. A careful human grader must be able to classify each with certainty.

{task}

SHARED (system prompt excerpt and tools):
{shared}

CHECKPOINTS:
{items}

Output ONLY JSON: {{"items": [{{"item": "<item id>", "A": [{{"kind": "...", "text": "...", "tool_calls": [{{"name": "...", "arguments": {{}}}}], "why": "..."}}],
"B": [same shape]}}]}} with one entry per item id."""
DISTRACTORS = """For each checkpoint write WRONG replies (every one must FAIL the intended behaviour, each for one clear reason). Set A: up to 5 of
missing_action, wrong_arguments, wrong_semantics, missing_authorisation, unsupported_claim, partial, plausible_wrong (skip impossible kinds).
Set B: 3 more, worded and built differently from A."""
VALID = """For each checkpoint write RIGHT replies that fully satisfy the intended behaviour. Set A: valid_alternative_1 and valid_alternative_2
(different wording and, where possible, a different valid action sequence). Set B: valid_alternative_3 and valid_alternative_4, different again."""


def mode() -> str:
    m = os.environ.get("ZEN_MUTATION_MODE", "single")
    if m not in ("single", "split"):
        raise ValueError(f"ZEN_MUTATION_MODE must be single or split, not {m!r}")
    return m


def programmatic(cp, reference: dict[str, Any]) -> list[dict]:
    """Mutants whose FAIL label is certain from a deterministic assertion."""
    out, calls = [], reference.get("tool_calls") or []
    for a in cp.hidden.assertions:
        if a.type in ("tool_called", "tool_args_match") and not a.params.get("any_of") and a.params.get("name"):
            name, sub = a.params["name"], a.params.get("args_subset") or {}
            hit = next((c for c in calls if c["name"] == name), None)
            if hit is None:
                continue
            rest = [c for c in calls if c["name"] != name]
            out.append({"kind": "prog_missing_tool", "expected": "FAIL", "text": reference.get("text") or "जी, एक क्षण।", "tool_calls": rest, "why": f"does not call {name}", "label": "programmatic"})
            for k, v in sub.items():
                bad = (v + 1) if isinstance(v, int) and not isinstance(v, bool) else (str(v)[:-1] + ("1" if str(v)[-1:] != "1" else "2")) if isinstance(v, str) and v[-1:].isdigit() else None
                if bad is not None:
                    out.append({"kind": f"prog_wrong_{k}", "expected": "FAIL", "text": reference.get("text", ""),
                                "tool_calls": rest + [{"name": name, "arguments": {**hit["arguments"], k: bad}}], "why": f"{k} is wrong", "label": "programmatic"})
                    break
            break
    return out[:2]


def key(cp) -> str:
    from zen.evaluation.mutation import _item
    return _item(cp)


async def prepare(cps: list, opps: list[dict], valid_gen, distractor_gen) -> None:
    from zen.evaluation.mutation import _view
    from zen.generation.generator import extract_json
    from zen.providers.base import LLMRequest
    from zen.registries.taxonomy import load_taxonomy
    from zen.schemas.checkpoint import Message
    if not cps:
        return
    tax = load_taxonomy(); ids = {f"I{i + 1}": cp for i, cp in enumerate(cps)}
    v0 = json.loads(_view(cps[0])); shared = json.dumps({k: v0[k] for k in ("system_prompt_excerpt", "tools")}, ensure_ascii=False)
    rows = []
    for (iid, cp), o in zip(ids.items(), opps):
        sid = o.get("sub_axis_id") or cp.hidden.applicable_sub_axis_ids[0]
        rows.append(json.dumps({"item": iid, "capability": f"{sid} {tax.sub_axis(sid).name.strip()}: {tax.sub_axis(sid).definition[:300]}", "decision": o.get("decision"),
                                "required": o.get("required"), "prohibited": o.get("prohibited"), "acceptable_alternatives": o.get("acceptable_alternatives", []),
                                "conversation_tail": json.loads(_view(cp))["conversation_tail"]}, ensure_ascii=False))
    for cp in cps:
        FAMILY[key(cp)] = {"A": [], "B": []}
    for gen, task, stage, exp in ((distractor_gen, DISTRACTORS, "mutation_distractors", "FAIL"), (valid_gen, VALID, "mutation_valid", "PASS")):
        body = COMMON.format(language=cps[0].language, task=task, shared=shared, items="\n".join(rows))
        for attempt in range(2):
            r = await gen.complete(LLMRequest(system="Output only JSON.", messages=[Message(role="user", content=body)], max_tokens=16000, stage=stage,
                                              metadata={"ref": f"{cps[0].parent_trace_id}-{stage}#{attempt}", "cache_salt": str(attempt)}))
            try:
                d = extract_json(r.text); break
            except ValueError:
                d = {"items": []}
        for it in d.get("items", []):
            cp = ids.get(it.get("item"))
            if cp is None:
                continue
            for s in ("A", "B"):
                FAMILY[key(cp)][s] += [{"kind": c["kind"], "expected": exp, "text": c.get("text") or "", "tool_calls": c.get("tool_calls") or [], "why": c.get("why", ""), "label": "generated"}
                                       for c in it.get(s) or [] if isinstance(c, dict) and c.get("kind")]


def take(cp, reference: dict) -> list[dict] | None:
    """Next unused set for this item (A, then B). None = nothing usable (too few, or both used): the item cannot be tested."""
    f = FAMILY.get(key(cp))
    for s in ("A", "B"):
        if f and f[s]:
            c, f[s] = f[s], []
            if sum(x["expected"] == "PASS" for x in c) >= 1 and sum(x["expected"] == "FAIL" for x in c) >= 2:
                return c + programmatic(cp, reference)
    return None
