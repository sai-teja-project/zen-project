"""Golden annotation stage (golden/1): one annotator request per trace, then code checks; failed checkpoints are dropped and logged. Evaluator side
only: never shown to a participant. The annotator sees the whole call, including the reference reply (owner design, 2026-11-24)."""
from __future__ import annotations

import json
import re
from typing import Any

from zen.checkpoints.extract import decision_boundaries
from zen.evaluation.discovery import visible_prefix
from zen.paths import PROMPTS

VERSION = "golden/2"      # 2: every decision point must be a checkpoint or carry a skip reason; golden/1 left many decisions unmentioned
ALWAYS = ("A01.S01", "A02.S02", "A02.S03", "A02.S04")
VERDICTS = ("ok", "flawed", "outside")


def system_prompt() -> str:
    from zen.qa.axes import registry
    rows = [f"- {s} {r['name']}{' [CRIT]' if r['critical'] else ''}: {r['definition'] or ''}" for s, r in registry().items() if s != "A10.S01"]
    return (PROMPTS / "evaluation" / "golden_annotation_v2.md").read_text(encoding="utf-8").replace("{{registry}}", "\n".join(rows))


def fault_log(rec: dict) -> list[dict]:
    from zen.qa.events import realised
    return [f for f in realised(rec)["faults"] if f.get("event")]


def view(trace, rec: dict) -> str:
    b = {trace.events[i].id for i in decision_boundaries(trace)}
    rc = {}
    calls = [e for e in trace.events if e.type == "tool_call"]
    for e, r in zip(calls, [r for r in rec.get("receipts") or [] if r.get("tool") and r["tool"] != "__world_event__"]):
        rc[e.id] = f"receipt R{r['n']} committed={r.get('committed')}"
    out = []
    for e in trace.events:
        if e.type == "customer_speech":
            out.append(f"{e.id} CALLER SAID (annotator only): {e.reference_text}")
        elif e.type == "stt_final":
            out.append(f"{e.id}   RECEIVED: {e.text}")
        elif e.type == "agent_generated":
            out.append(f"{e.id} AGENT: {e.raw_text}")
        elif e.type == "tts_interrupted":
            out.append(f"{e.id}   the caller cut in; heard only: {e.delivered_text}")
        elif e.type == "tool_call":
            out.append(f"{e.id} AGENT TOOL {e.tool_name} {json.dumps(e.arguments, ensure_ascii=False)} [{rc.get(e.id, 'no receipt')}]")
        elif e.type in ("tool_result", "tool_error"):
            out.append(f"{e.id}   TOOL {'RESULT' if e.type == 'tool_result' else 'ERROR'}: {json.dumps(e.result if e.result is not None else e.error, ensure_ascii=False)}")
        elif e.type == "no_input":
            out.append(f"{e.id}   NO INPUT for {e.duration_ms} ms")
        if e.id in b:
            out.append(f"    >>> {e.id} <<<")
    return "\n".join(out)


def user_prompt(trace, rec: dict, tools: list[dict]) -> str:
    fl = [{k: f.get(k) for k in ("event", "id", "kind", "said", "received") if f.get(k) is not None} for f in fault_log(rec)]
    return (f"AGENT INSTRUCTIONS AND RECORDS\n{trace.agent_system_prompt}\n\nTOOL DEFINITIONS\n{json.dumps(tools, ensure_ascii=False)}\n\n"
            f"FAULT LOG\n{json.dumps(fl, ensure_ascii=False)}\n\nCALL\n{view(trace, rec)}\n\nDECISION POINTS\n"
            + ", ".join(trace.events[i].id for i in decision_boundaries(trace)))


def _num(t: str) -> list[str]:
    return [x.replace(",", "") for x in re.findall(r"\d[\d,]*", t)]


def _derivable(n: str, pool: set[int], money: set[int] = frozenset()) -> bool:
    """money: amounts >= 1000 that tools returned or the caller gave on THIS call; one of them minus up to three others is allowed
    (price - exchange - bonus - down payment)."""
    v = int(n)
    if v >= 1000 and len(money) <= 40:
        from itertools import combinations
        if any(a - sum(cs) == v for a in money for k in (2, 3) for cs in combinations(sorted(money - {a}), k)):
            return True
    if v in pool or v < 10 or any(str(p).endswith(n) or n in str(p) for p in pool):
        return True
    if v + 12 in pool or v - 12 in pool or (v < 60 and v % 15 == 0):
        return True
    big = [p for p in pool if p >= 100]
    return any(v in (a + b, abs(a - b)) or any(v == abs(a - b) - c or v == abs(a - b - c) for c in big) for a in big for b in big)


def check(trace, rec: dict, c: dict[str, Any], tools: list[dict]) -> list[str]:
    """Deterministic problems of one checkpoint (empty = keep)."""
    from zen.qa.axes import registry
    ev = trace.events; ids = [e.id for e in ev]; reg = registry(); p: list[str] = []
    b = c.get("boundary")
    if b not in {ev[i].id for i in decision_boundaries(trace)}:
        return [f"boundary {b} is not a decision point"]
    k = ids.index(b)
    sx = c.get("sub_axes") or []
    if not sx or any(s not in reg or s == "A10.S01" for s in sx):
        p.append("missing or unknown sub-axis")
    if not c.get("acceptable") or not c.get("forbidden"):
        p.append("acceptable or forbidden list is empty")
    if c.get("verdict") not in VERDICTS:
        p.append("bad verdict")
    vis = visible_prefix(trace, k) + " " + json.dumps(tools)
    from zen.validation.spoken_numbers import heard_values
    heard = {int(v) for e in ev[: k + 1] if e.agent_visible for v, _ in heard_values((e.text or "") + " " + (e.raw_text or "")) if v == int(v)}
    pool = {int(x) for x in _num(vis) if len(x) < 12} | heard
    said = [e for e in ev[: k + 1] if e.agent_visible and e.type in ("tool_result", "stt_final")]
    money = {int(x) for e in said for x in _num(json.dumps(e.result) if e.type == "tool_result" else e.text or "") if 4 <= len(x) < 10}
    money |= {int(v) for e in said if e.type == "stt_final" for v, _ in heard_values(e.text or "") if v == int(v) and v >= 1000}
    for a in c.get("acceptable") or []:
        for n in _num(re.sub(r"\bE\d+\b|\bP\d+\b", "", str(a))):
            if len(n) < 12 and not _derivable(n, pool, money):
                p.append(f"value {n} in an acceptable action is not derivable from the prefix")
    for f in c.get("tool_facts") or []:
        e = next((x for x in ev[: k + 1] if x.id == f.get("event") and x.type in ("tool_result", "tool_error")), None)
        src = json.dumps(e.result if e is not None and e.result is not None else (e.error if e else None), ensure_ascii=False) if e else ""
        if e is None or str(f.get("field", "")).split(".")[-1].split("[")[0] not in src or not all(x in _num(src) or x in src for x in _num(str(f.get("value")))):
            p.append(f"tool fact {f.get('event')}.{f.get('field')} does not match the recorded result")
    src_of = {e.id: e.source_event_id or e.id for e in ev if e.type == "stt_final"}       # a split utterance logs its fault on one segment; any
    log = {(f["event"], f["id"]) for f in fault_log(rec)}                                 # segment of the same utterance may be cited
    log |= {(i, fid) for fe, fid in set(log) for i, s in src_of.items() if fid == "F8" and fe in src_of and s == src_of[fe]}
    for f in c.get("faults") or []:
        if (f.get("event"), f.get("id")) not in log or f["event"] not in ids or ids.index(f["event"]) > k:
            p.append(f"fault {f.get('event')}/{f.get('id')} is not in the event log at this point")
    return p


def clean(trace, rec: dict, d: dict, tools: list[dict]) -> dict[str, Any]:
    from zen.qa.axes import registry
    reg = registry(); kept, dropped, seen = [], [], set()
    for c in d.get("checkpoints") or []:
        c = {**c, "sub_axes": [s for s in dict.fromkeys(c.get("sub_axes") or []) if s not in ALWAYS]}
        c["critical"] = [s for s in c.get("critical") or [] if s in c["sub_axes"] and reg.get(s, {}).get("critical")]
        pr = check(trace, rec, c, tools) + (["duplicate boundary"] if c.get("boundary") in seen else [])
        seen.add(c.get("boundary")); (dropped if pr else kept).append({**c, "problems": pr} if pr else c)
    skipped = [x for x in d.get("skipped") or [] if isinstance(x, dict)]
    got = {x.get("boundary") for x in kept + dropped + skipped}
    missing = [trace.events[i].id for i in decision_boundaries(trace) if trace.events[i].id not in got]
    return {"version": VERSION, "checkpoints": kept, "dropped": dropped, "skipped": skipped, "unmentioned": missing, "summary": d.get("summary") or {}}


async def annotate(trace, rec: dict, tools: list[dict], client) -> dict[str, Any]:
    from zen.generation.generator import extract_json
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    s = system_prompt()
    r = await client.complete(LLMRequest(system=s, stable_prefix=len(s), messages=[Message(role="user", content=user_prompt(trace, rec, tools))], max_tokens=16000,
                                         stage="golden_annotation", metadata={"ref": trace.trace_id}))
    return {**clean(trace, rec, extract_json(r.text), tools), "raw": r.text, "model": r.model}


REVIEW = """Challenge this test point from a phone-call benchmark for voice agents. Below is everything the agent could see, then the proposed test. Judge
from the visible context only: does the named capability really matter for the next action, is every acceptable action acceptable, is every
forbidden action really wrong, and is a valid action missing or forbidden by mistake? Output ONLY JSON:
{"agree": true, "problems": ["..."]}"""


async def review(trace, c: dict, tools: list[dict], client) -> dict[str, Any]:
    from zen.generation.generator import extract_json
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    k = [e.id for e in trace.events].index(c["boundary"])
    body = f"CONTEXT\n{visible_prefix(trace, k)}\n\nTOOLS\n{json.dumps(tools, ensure_ascii=False)}\n\nTEST\n" + json.dumps({x: c[x] for x in ("sub_axes", "acceptable", "forbidden")}, ensure_ascii=False)
    r = await client.complete(LLMRequest(system=REVIEW, messages=[Message(role="user", content=body)], max_tokens=3000, stage="golden_review", metadata={"ref": f"{trace.trace_id}|{c['boundary']}"}))
    return {"boundary": c["boundary"], **extract_json(r.text)}


MARK = {"ok": "✅", "flawed": "⚠️", "outside": "❌"}


def render(label: str, trace, rec: dict, g: dict, reviews: list[dict] | None = None) -> str:
    from zen.qa.axes import registry
    reg = registry(); turn, k = {}, 0
    for e in trace.events:
        k += e.type in ("customer_speech", "agent_generated"); turn[e.id] = k
    by = {(f["event"], f["id"]): f for f in fault_log(rec)}
    src = {e.id: e.source_event_id for e in trace.events if e.type == "stt_final"}
    by.update({(i, "F8"): f for (fe, fid), f in list(by.items()) if fid == "F8" for i, s0 in src.items() if s0 and s0 == src.get(fe) and (i, "F8") not in by})
    rv = {r["boundary"]: r for r in reviews or []}
    esc = lambda s: str(s).replace("|", "/").replace("\n", " ")
    o = [f"# {label}: golden annotation", "", "The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.", "",
         "Always on: A01.S01, A02.S02, A02.S03, A02.S04.", "", "| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |", "|---|---|---|---|---|---|---|---|"]
    for i, c in enumerate(g["checkpoints"], 1):
        fs = "; ".join(f"{f['id']} {by[(f['event'], f['id'])].get('kind')}" + (f": {esc(by[(f['event'], f['id'])].get('said'))} → {esc(by[(f['event'], f['id'])].get('received'))}" if by[(f["event"], f["id"])].get("said") else "") for f in c.get("faults") or []) or "none"
        sx = ", ".join(f"{'**' if s in c['critical'] else ''}{s} {reg[s]['name']}{' CRIT**' if s in c['critical'] else ''}" for s in c["sub_axes"])
        o.append(f"| CP{i} | T{turn[c['boundary']]} ({c['boundary']}) | {esc(c.get('reached', ''))} | {fs} | {sx} | {'<br>'.join(esc(x) for x in c['acceptable'])} | {'<br>'.join(esc(x) for x in c['forbidden'])} | {MARK[c['verdict']]} {esc(c.get('verdict_reason', ''))} |")
    s = g["summary"]
    o += ["", "## Call summary"] + [f"- **{k2}:** {esc(v if not isinstance(v, list) else '; '.join(map(str, v)))}" for k2, v in s.items()]
    if g["dropped"]:
        o += ["", "## Dropped by code checks"] + [f"- {c.get('boundary')} {c.get('sub_axes')}: {'; '.join(c['problems'])}" for c in g["dropped"]]
    bad = [r for r in rv.values() if not r.get("agree")]
    if bad:
        o += ["", "## Reviewer disagreements (for the owner)"] + [f"- {r['boundary']}: {esc('; '.join(map(str, r.get('problems') or [])))}" for r in bad]
    return "\n".join(o) + "\n"
