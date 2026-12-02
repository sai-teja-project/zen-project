"""Bundle additions (owner 2026-12-01, item 15). ₹0, stored data only; every number computed here, every text passed through the production-text guard.
extend(c, call, rows, ev, profiles, guard, ref, tools, commit) adds to one call's record: turn_budget, caller_guard, tool_inline, number_grounding,
plan_context, tokens, audit_full, adjudication_votes, pickup, script_turns, realism_verdict, provisional."""
from __future__ import annotations

import collections
import json
import re
import subprocess
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
GENERIC = {"noise", "filler_wait", "self_correction", "retry", "value_in_fragments"}


@lru_cache(maxsize=8)
def profiles_at(commit: str | None) -> dict:
    """provider profiles as they were at the commit the call ran on (the tightener's thinking level changed afterwards)."""
    import yaml
    try:
        txt = subprocess.run(["git", "show", f"{commit}:configs/providers/profiles.yaml"], cwd=REPO, capture_output=True, text=True, check=True).stdout
        return yaml.safe_load(txt)["profiles"]
    except Exception:  # noqa: BLE001
        from zen.providers.base import load_profiles
        return load_profiles()


def sp_of(tr: dict) -> list[dict]:
    out = []
    for i, e in enumerate(tr.get("events") or []):
        if e.get("type") == "agent_generated" and (e.get("raw_text") or "").strip():
            out.append({"who": "agent", "id": e.get("id"), "ix": i, "text": (e.get("raw_text") or "").replace("<end_call/>", "").strip()})
        elif e.get("type") == "customer_speech" and (e.get("reference_text") or "").strip():
            out.append({"who": "caller", "id": e.get("id"), "ix": i, "text": e["reference_text"].strip()})
    return out


def goal_at(tr: dict, plan: dict, ix: int) -> dict:
    from zen.engine import call_ending as CE
    g = CE.goal_status(plan.get("archetype") or "", (tr.get("events") or [])[:ix])
    return {"goal_done": bool(g["goal_done"] or g["handoff"]), "label": g["label"]}


def beat_state(beats: list[dict], turn) -> dict:
    n = int(turn) if str(turn).isdigit() else None
    pending = [b for b in beats if n is None or b.get("turn") in (None, "post-call reconciliation") or (isinstance(b.get("turn"), int) and b["turn"] >= n)]
    cur = next((b for b in beats if not (isinstance(b.get("turn"), int) and n is not None and b["turn"] < n)), None)
    return {"position": (cur or {}).get("k"), "kind": (cur or {}).get("kind"), "pending": [b.get("kind") for b in pending]}


# ---- turn budget ----------------------------------------------------------------------------------------------------------------------------
def turn_budget(call: dict, guard) -> dict:
    from zen.engine import call_ending as CE
    from zen.engine import turn_budget as TB
    side, tr, plan = call.get("side") or {}, call.get("trace") or {}, call.get("plan") or {}
    tb = side.get("turn_budget"); beats = side.get("beats") or []; en = CE.ending(tr, side); g = CE.goal_status(plan.get("archetype") or "", tr.get("events") or [])
    cap = (tb or {}).get("cap") or 12; sp = sp_of(tr); ag = [x for x in sp if x["who"] == "agent"]; cl = [x for x in sp if x["who"] == "caller"]
    ct = side.get("closing_turn") or {}; forced = ct.get("after") == "turn_cap"
    pending = bool(en["cap_hit"] and not (g["goal_done"] or g["handoff"]))
    return {"cap": cap, "cap_source": "turn-budget/1 (ref2 p90/2)" if tb else "legacy constant (12 agent turns)", "agent_turns_total": len(ag),
            "beat_turns": [{"kind": b.get("kind"), "plant": b.get("plant"), "fired_turn": b.get("turn")} for b in beats if b.get("kind") in TB.FREE_BEATS and b.get("done")],
            "free_turns": TB.free_turns(beats), "counted_toward_cap": len(ag) - (1 if forced else 0) - TB.free_turns(beats), "cap_hit": en["cap_hit"], "goal_sets": g["goal_sets"], "goal_done": g["label"],
            "goal_pending_at_cap": pending, "FLAG_cap_hit_with_goal_pending": pending, "grace_used": (tb or {}).get("grace_used", 0),
            "forced_closing": {"forced": forced, "text": guard(ag[-1]["text"])[:300] if forced and ag else None, "goal_pending_flag": ct.get("goal_pending")},
            "caller_last_request_before_close": guard(cl[-1]["text"])[:240] if cl else None}


# ---- caller guard detail -----------------------------------------------------------------------------------------------------------------------
def caller_guard(call: dict, ev: list[dict], guard) -> list[dict]:
    from zen.engine.caller_guard import asks_for_value
    side, tr, plan = call.get("side") or {}, call.get("trace") or {}, call.get("plan") or {}; beats = side.get("beats") or []; sp = sp_of(tr)
    cl = [x for x in sp if x["who"] == "caller"]; final = {e.get("turn"): (e.get("payload") or {}).get("text") for e in ev if e.get("type") == "caller_said"}
    items = []
    for a in side.get("caller_attempts") or []:
        n = a.get("turn"); nud = str(a.get("nudge") or ""); kind = "answer_first" if nud.startswith("Answer the agent") else "early_end" if nud.startswith("Do not end") else "other"
        c = cl[n - 1] if isinstance(n, int) and 1 <= n <= len(cl) else None
        prev = next((x for x in reversed(sp) if c and x["ix"] < c["ix"] and x["who"] == "agent"), None)
        gs = a.get("goal_done") if "goal_done" in a else (goal_at(tr, plan, c["ix"])["goal_done"] if c else None)
        asks = asks_for_value(prev["text"]) if prev else None
        cls = ("hang-up was natural (goal done)" if gs else "premature (goal not done)") if kind == "early_end" else \
              ("guard v1 false positive (the agent line asked for no number or id)" if asks is False else "genuine violation (a value was requested)") if kind == "answer_first" else "other"
        items.append({"turn": n, "attempt_id": a.get("attempt_id"), "type": f"caller:{kind}", "goal_state": {"goal_done": gs}, "beat": beat_state(beats, n), "rejected_text": guard(a.get("first") or "")[:300],
                      "nudge_text": nud[:300], "regenerated_text": guard(a.get("regenerated") or final.get(n) or (c or {}).get("text") or "")[:300], "agent_line_before": guard((prev or {}).get("text") or "")[:300],
                      "classification": cls, "mapping_note": "turn-to-event mapping is positional (approximate)" if "regenerated" not in a else None})
    for t in side.get("turn_attempts") or []:
        if t.get("role") != "customer" or not t.get("gates"): continue
        n = t.get("turn"); c = cl[n - 1] if isinstance(n, int) and 1 <= n <= len(cl) else None; gs = goal_at(tr, plan, c["ix"])["goal_done"] if c else None
        gname = ",".join(g if isinstance(g, str) else str(g.get("gate")) for g in (t["gates"] if isinstance(t["gates"], list) else list(t["gates"])))
        items.append({"turn": n, "attempt_id": t.get("attempt_id"), "type": f"caller_per_turn_gate:{gname}", "goal_state": {"goal_done": gs}, "beat": beat_state(beats, n), "rejected_text": guard(t.get("text") or "")[:300],
                      "nudge_text": "(gate reason sent to the regeneration)", "regenerated_text": guard((c or {}).get("text") or "")[:300],
                      "classification": ("hang-up was natural (goal done)" if gs else "premature (goal not done)") if "hangup" in gname else "other caller gate"})
    return items


# ---- tool results inline and per-number grounding -----------------------------------------------------------------------------------------------
def flatten(x, path="", out=None) -> list[tuple[str, str]]:
    out = [] if out is None else out
    if isinstance(x, dict):
        for k, v in x.items(): flatten(v, f"{path}.{k}" if path else str(k), out)
    elif isinstance(x, list):
        for i, v in enumerate(x): flatten(v, f"{path}[{i}]", out)
    elif isinstance(x, (int, float)) and not isinstance(x, bool): out.append((path, str(int(x)) if float(x).is_integer() else str(x)))
    elif isinstance(x, str):
        for m in re.findall(r"\d[\d,.]*", x): out.append((path, m.replace(",", "").rstrip(".")))
    return out


def numbers(text: str) -> list[str]:
    return [n for n in dict.fromkeys(m.rstrip(",.") for m in re.findall(r"\d[\d,]*(?:[.:]\d+)?[,.]?", text)) if len(re.sub(r"\D", "", n)) >= 2]


def grounding(text: str, upto_ev: list, state: dict, heard: str, prompt: str) -> list[dict]:
    from zen.engine import derived_date as DD
    from zen.validation.validators import _derived_from
    srcs: list[tuple[str, str]] = []
    for e in upto_ev:
        if e.get("type") == "tool_result": srcs += [(f"tool:{e.get('tool_name')}.{p} ({e.get('id')})", v) for p, v in flatten(e.get("result"))]
    srcs += [(f"record:{p}", v) for p, v in flatten(state)]
    out = []; blob = json.dumps([e.get("result") for e in upto_ev if e.get("type") == "tool_result"], ensure_ascii=False, default=str) + json.dumps(state, ensure_ascii=False, default=str) + (prompt or "")
    results = [e.get("result") for e in upto_ev if e.get("type") == "tool_result"]; dd = set(DD.judge(text, state, results)["derived"])
    raw = json.dumps(results, ensure_ascii=False, default=str) + json.dumps(state, ensure_ascii=False, default=str) + (prompt or "")
    years = {str(d.year) for d in DD.derived_dates(state, results)}
    for n in numbers(text):
        c = n.replace(",", "").rstrip("."); hit = next((s for s, v in srcs if v == c or v.rstrip("0").rstrip(".") == c), None)
        if hit: out.append({"number": n, "source": hit}); continue
        if ":" in c and (c in raw or c in heard or f'"{c}' in raw):                                  # a time as stated in a slot or record, e.g. 11:00-12:00
            out.append({"number": n, "source": "time in a returned slot or record"}); continue
        if ":" in c and re.search(rf"\b{re.escape(c)}", raw): out.append({"number": n, "source": "time in a returned slot or record"}); continue
        if c in years: out.append({"number": n, "source": "year of a derived date"}); continue
        if re.sub(r"[\s,]", "", c) in re.sub(r"[\s,]", "", heard): out.append({"number": n, "source": "caller said (read-back)"}); continue
        if c.isdigit() and int(c) in dd: out.append({"number": n, "source": "derived date: call date + a returned duration"}); continue
        try:
            if _derived_from(c.split(".")[0], blob + heard): out.append({"number": n, "source": "derived from returned values (sum, difference or product)"}); continue
        except Exception:  # noqa: BLE001
            pass
        out.append({"number": n, "source": "UNGROUNDED"})
    return out


def tool_inline(call: dict, guard) -> list[dict]:
    """each agent turn with the tool calls and results that came just before it, and its per-number grounding."""
    tr = call.get("trace") or {}; ev = tr.get("events") or []; state = tr.get("initial_state") or {}; prompt = tr.get("agent_system_prompt") or ""
    out, pending_tools = [], []
    for i, e in enumerate(ev):
        t = e.get("type")
        if t == "tool_call": pending_tools.append({"call": e.get("tool_name"), "id": e.get("id"), "arguments": e.get("arguments") or e.get("args")})
        elif t in ("tool_result", "tool_error"):
            for p in reversed(pending_tools):
                if p.get("result") is None and p["call"] == e.get("tool_name"): p["result"] = e.get("result") if t == "tool_result" else {"error": e.get("result") or e.get("error")}; p["result_id"] = e.get("id"); break
        elif t == "agent_generated" and (e.get("raw_text") or "").strip():
            heard = " ".join((x.get("text") or "") for x in ev[:i] if x.get("type") == "stt_final")
            txt = (e.get("raw_text") or "").replace("<end_call/>", "").strip()
            out.append({"id": e.get("id"), "text": guard(txt)[:500], "tools_before": [{**p, "result": json.loads(guard(json.dumps(p.get("result"), ensure_ascii=False, default=str))) if p.get("result") is not None and not guard(json.dumps(p.get("result"), ensure_ascii=False, default=str)).startswith("[withheld") else p.get("result")} for p in pending_tools],
                        "numbers": grounding(txt, ev[:i], state, heard, prompt)}); pending_tools = []
    return out


# ---- plan context ------------------------------------------------------------------------------------------------------------------------------
def plan_context(call: dict, guard) -> dict:
    side, plan = call.get("side") or {}, call.get("plan") or {}; cv = side.get("caller_view") or {}
    return {"persona": plan.get("persona"), "planned_outcome": plan.get("outcome_planned"), "circumstance": plan.get("circumstance"), "caller_private": {k: (guard(json.dumps(v, ensure_ascii=False, default=str))[:900] if not isinstance(v, str) else guard(v)[:900]) for k, v in cv.items() if k in ("reason_for_call", "objectives", "beliefs", "decision_rules", "constraints", "intentions", "knows", "does_not_know")},
            "beat_queue": [{"k": b.get("k"), "kind": b.get("kind"), "plant": b.get("plant"), "line": b.get("line"), "fired_at_turn": b.get("turn"), "done": b.get("done")} for b in side.get("beats") or []],
            "dropped_beats": side.get("dropped_beats"), "natural_hangups": side.get("natural_hangups")}


# ---- tokens per request / role / turn ---------------------------------------------------------------------------------------------------------------
REFS = [("agent", re.compile(r"-agent-(?P<k>\d+)-(?P<r>\d+)(?:-R(?P<a>\d+))?$")), ("tightener", re.compile(r"-a(?P<k>\d+)-(?:orig-)?(?:tighten|T)")), ("tightener", re.compile(r"-a(?P<k>\d+)-.*tighten")),
        ("caller", re.compile(r"-c(?P<k>\d+)(?:-R(?P<a>\d+))?$")), ("adjudicator", re.compile(r"-v\d+$")), ("auditor", re.compile(r"^audit-gate")), ("planner", re.compile(r"storyline|planner"))]


def tokens(rows: list[dict], profiles: dict) -> dict:
    reqs = []
    for r in rows:
        if r.get("error"): continue
        ref = str(r.get("ref") or ""); role, turn, att = None, None, None
        for name, rx in REFS:
            m = rx.search(ref)
            if m: role = name; turn = int(m.groupdict().get("k")) if m.groupdict().get("k") else None; att = m.groupdict().get("a"); break
        role = role or str(r.get("stage")); p = profiles.get(r.get("profile")) or {}; stage = r.get("stage")
        lvl = (p.get("thinking_level_by_stage") or {}).get(stage) or p.get("thinking_level") or (p.get("reasoning_budget") or {}).get({"v3_caller": "v3_caller", "v3_agent": "v3_agent"}.get(stage, stage)) or "provider default"
        inp, ca, cw, o, rs = (r.get(k) or 0 for k in ("input_tokens", "cached_tokens", "cache_write_tokens", "output_tokens", "reasoning_tokens"))
        reqs.append({"role": role, "turn": turn, "attempt": att, "ref": ref, "profile": r.get("profile"), "thinking_level_configured": lvl, "input_uncached": max(0, inp - ca - cw), "cached": ca, "output": max(0, o - rs), "reasoning": rs,
                     "latency_s": round((r.get("latency_ms") or 0) / 1000, 2), "usd": round(r.get("cost_usd") or 0, 5), "finish": r.get("finish")})
    by = collections.defaultdict(lambda: collections.Counter())
    for q in reqs:
        b = by[(q["role"], q["turn"])]
        for k in ("input_uncached", "cached", "output", "reasoning"): b[k] += q[k]
        b["usd"] += q["usd"]; b["requests"] += 1
    return {"requests": reqs, "per_role_turn": [{"role": k[0], "turn": k[1], **{a: (round(v, 5) if a == "usd" else v) for a, v in c.items()}} for k, c in sorted(by.items(), key=lambda kv: (kv[0][0], kv[0][1] or 0))],
            "note": "thinking level is the profile configuration at the call's commit; the ledger stores tokens, not the requested level"}


# ---- audit and adjudication --------------------------------------------------------------------------------------------------------------------
def audit_full(call: dict, ev: list[dict], guard) -> list[dict]:
    from zen.engine import call_ending as CE
    from zen.engine.audit_gate import attribute
    side, tr = call.get("side") or {}, call.get("trace") or {}; turns = side.get("final_turns") or []; eb = CE.ended_by(tr); out = []
    raw = [(e.get("payload") or {}) for e in ev if e.get("type") == "audit" and (e.get("payload") or {}).get("stage") == "parse"]
    for run in side.get("audit_runs") or []:
        for k, v in (run.get("failures") or {}).items():
            for x in v if isinstance(v, list) else [v]:
                m = re.match(r"audit (\w+) \((\w+)\): (.*)", str(x), re.S); item = m.group(1) if m else "?"
                kk = int(k) if str(k).isdigit() else k
                out.append({"auditor": run.get("auditor"), "screening_only": bool(run.get("screening_only")), "turn": k, "item": item, "rule": m.group(2) if m else None, "full_text": guard(str(x)),
                            "attribution": attribute(item, kk, turns, eb), "turn_text": guard((turns[kk].get("text") or turns[kk].get("said") or "")[:300]) if isinstance(kk, int) and kk < len(turns) else None})
    return [{"findings": out, "raw_auditor_replies": [guard(json.dumps(r.get("json"), ensure_ascii=False, default=str))[:1500] for r in raw]}]


def adjudication_votes(call: dict, rows: list[dict]) -> list[dict]:
    served = sorted({r.get("served_model") or r.get("model") for r in rows if r.get("stage") == "adjudicate" and not r.get("error")} - {None})
    prof = sorted({r.get("profile") for r in rows if r.get("stage") == "adjudicate"} - {None})
    out = []
    for a in (call.get("side") or {}).get("adjudications") or []:
        out.append({"gate": a.get("gate"), "event": a.get("event"), "message": a.get("message"), "voter_profile": prof, "voter_served_model": served, "n_votes": len(a.get("votes") or []),
                    "votes": [{"verdict": v.get("verdict"), "reason": v.get("reason")} for v in a.get("votes") or []], "tally": a.get("tally"), "decision": a.get("decision"), "version": a.get("version")})
    return out


# ---- per-turn script, pickup, realism ---------------------------------------------------------------------------------------------------------------
def script_turns(call: dict, lang: str, guard) -> dict:
    from zen.simulation import stt_profile as SP
    import stt_script_features as F
    tr = call.get("trace") or {}; mk, ln = F.markers(lang), F.loanwords_native(lang); prof = SP.profile_for_plan(call.get("plan") or {}, lang)
    cf = [(e.get("id"), F.features(e.get("text") or "", lang, mk, ln), e.get("text")) for e in tr.get("events") or [] if e.get("type") == "stt_final"]
    viol = {v["turn"]: v for v in SP.caller_violations([x[1] for x in cf], prof)}
    caller = [{"n": i + 1, "event": c[0], "label": c[1]["label"], "profile": prof, "violation": viol.get(i + 1)} for i, c in enumerate(cf)]
    agent = []
    for x in sp_of(tr):
        if x["who"] != "agent": continue
        v = SP.agent_turn_script(x["text"], lang); agent.append({"event": x["id"], "verdict": v["verdict"], "native_in_latin": v.get("native_in_latin"), "english_transliterated": v.get("english_transliterated"), "whole_reply_latin": v.get("whole_reply_latin")})
    return {"caller_profile": prof, "caller_turns": caller, "agent_turns": agent}


def pickup(call: dict, guard) -> dict:
    tr = call.get("trace") or {}; d = (call.get("plan") or {}).get("direction")
    first = next((e for e in tr.get("events") or [] if e.get("type") == "customer_speech" and (e.get("reference_text") or "").strip()), None)
    return {"direction": d, "pickup_line": guard(first["reference_text"].strip()) if d == "outbound" and first else None, "event": (first or {}).get("id") if d == "outbound" else None}


def realism(call: dict, ref: dict, lang: str, script: dict) -> dict:
    from zen.evaluation import ref2_metrics as M, realism_verdict as RV
    tr = call.get("trace") or {}; f = M.features(M.turns_from_trace(tr)); agg = M.aggregate([f], 20)["stats"]
    af = sum(1 for a in script["agent_turns"] if a["verdict"] == "fail"); cv = sum(1 for c in script["caller_turns"] if c["violation"])
    return RV.verdict(ref.get(lang[:2], {}).get("stats", {}), agg, f["agent_turns"], af, cv)


def extend(c: dict, call: dict, rows: list[dict], ev: list[dict], profiles: dict, guard, ref: dict, commit: str | None, dirty: list | None) -> None:
    lang = c["language"]; pa = profiles_at(commit)
    c["turn_budget"] = turn_budget(call, guard); c["caller_guard"] = caller_guard(call, ev, guard); c["tool_inline"] = tool_inline(call, guard); c["plan_context"] = plan_context(call, guard)
    c["tokens"] = tokens(rows, pa); c["audit_full"] = audit_full(call, ev, guard); c["adjudication_votes"] = adjudication_votes(call, rows); c["pickup"] = pickup(call, guard)
    c["script_turns"] = script_turns(call, lang, guard); c["realism_verdict"] = realism(call, ref, lang, c["script_turns"])
    c["provisional"] = bool(dirty) or not commit
    c["provisional_reason"] = f"ran on commit {str(commit)[:8]} with {len(dirty or [])} uncommitted file(s)" if c["provisional"] else None
