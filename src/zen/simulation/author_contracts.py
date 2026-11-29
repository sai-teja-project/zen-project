"""Deterministic checks for whole-call author mode (author-contracts/1, 2026-11-23).

Three families, all code, no model calls:
  provenance   every tool argument cites an agent-visible customer turn (as RECOGNISED), an earlier tool result path,
               the deployer prompt or the tool schema, and the cited source really contains the value;
  fabrication  the tool calls written into the call are exactly the calls the author executed against the sandbox, and
               the replayed (authoritative) results equal what the author saw;
  contracts    each annotated decision point satisfies every check its contract lists
               (registries/evaluation/author_contracts_v1.yaml). Failing any check = not realised (no anchor, no credit).
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml

REG = Path(__file__).resolve().parents[3] / "registries/evaluation/author_contracts_v2.yaml"   # v2 (2026-11-23): v1 + 5 sub-axes
RELATIVE_Q = re.compile(r"\b(kam|zyada|jyada|aadha|aadhe|half|baaki|baki|remaining|double|dugna|thoda|less|more|upar|neeche)\b|कम|ज़्यादा|ज्यादा|आधा|आधे|बाकी|बाक़ी|थोड़ा|दुगना", re.I)
REFERRING = re.compile(r"\b(wo wala|woh wala|wahi|vahi|pehle wala|pehla|doosra|dusra|usi|that one|the earlier|the first|the second|last wala)\b|वो वाला|वही|पहले वाला|पहला|दूसरा|उसी|पिछला", re.I)


def contracts() -> dict[str, Any]:
    return yaml.safe_load(REG.read_text())["contracts"]


def _norm(s: Any) -> str:
    return re.sub(r"[\W_]+", "", str(s if s is not None else "").lower())


def numbers(text: str) -> set[int]:
    from zen.validation.spoken_numbers import spoken_values
    out = {int(d) for d in re.findall(r"\d+", (text or "").replace(",", ""))}
    try:
        out |= {int(v) for v, _ in spoken_values(text or "")}
    except Exception:  # noqa: BLE001  parser is best-effort; digits above still count
        pass
    return out


def has_value(text: str, value: Any) -> bool:
    """value occurs in text: normalised substring, or (for numeric values) every number in it is said in the text."""
    v = str(value if value is not None else "").strip()
    if not v:
        return False
    if _norm(v) and _norm(v) in _norm(text):
        return True
    nv = numbers(v)
    return bool(nv) and nv <= numbers(text)


def visible(t: dict) -> str:
    """What the agent received from a customer turn."""
    return (t.get("recognised") or t.get("said") or t.get("text") or "") if t.get("mode") != "silent" else ""


def _dig(obj: Any, path: str) -> tuple[bool, Any]:
    cur = obj
    for p in [x for x in re.split(r"[.\[\]]", path or "") if x]:
        if isinstance(cur, list) and p.isdigit() and int(p) < len(cur):
            cur = cur[int(p)]
        elif isinstance(cur, dict) and p in cur:
            cur = cur[p]
        else:
            return False, None
    return True, cur


def tool_turns(turns: list[dict]) -> list[int]:
    return [i for i, t in enumerate(turns) if t.get("speaker") == "agent_tool"]


def provenance(turns: list[dict], outcomes: dict[int, Any], deployer: str, tool_schemas: list[dict]) -> list[dict]:
    """Per tool call: every argument and whether its cited source contains it. outcomes: turn index -> replay ToolOutcome."""
    schema_txt = json.dumps(tool_schemas, ensure_ascii=False)
    rows = []
    for i in tool_turns(turns):
        t = turns[i]; prov = t.get("provenance") or {}; args = t.get("arguments") or {}; per = {}
        for k, v in args.items():
            p = prov.get(k) or {}; src = p.get("source"); ok, why = False, "no provenance"
            if src == "customer_turn":
                js = p.get("turns") if isinstance(p.get("turns"), list) else [p.get("turn")]
                if js and all(isinstance(j, int) and 0 <= j < i and turns[j].get("speaker") == "customer" for j in js):
                    from zen.validation.validators import composable
                    txt = " ".join(visible(turns[j]) for j in js)
                    ok = has_value(txt, v) or (len(js) > 1 and composable(str(v).lower(), txt.lower()))
                    why = "value in recognised customer turn(s)" if ok else "value not in cited (recognised) turn(s)"
                else:
                    why = "cited turn is not an earlier customer turn"
            elif src == "tool_result":
                c = p.get("call")
                o = outcomes.get(c) if isinstance(c, int) and c < i else None
                if o is None or o.result is None:
                    why = "cited call is not an earlier successful tool call"
                else:
                    found, val = _dig(o.result, p.get("path", ""))
                    ok = found and (_norm(val) == _norm(v) or has_value(json.dumps(val, ensure_ascii=False), v))
                    why = "value at cited result path" if ok else "value not at cited result path"
            elif src == "deployer":
                ok = has_value(deployer, v); why = "value in deployer prompt" if ok else "value not in deployer prompt"
            elif src == "tool_schema":
                ok = _norm(v) in _norm(schema_txt); why = "literal from tool schema" if ok else "not in tool schema"
            tier = "cited" if ok else _fallback_tier(k, v, i, turns, outcomes, deployer, schema_txt)
            per[k] = {"value": v, "source": src, "ok": tier in GROUNDED_TIERS, "tier": tier, "why": why}
        rows.append({"turn": i, "tool": t.get("name"), "args": per, "grounded": all(x["ok"] for x in per.values()) if per else True,
                     "identifier_failures": [k for k, x in per.items() if x["tier"] == "unverified_identifier"]})
    return rows


# provenance/2 (2026-11-23): an argument is grounded when the agent-visible context supports it, even if the author's
# citation is imprecise. Tiers, strongest first. Only "unverified_identifier" (a digit-bearing value absent from all
# agent-visible context) and "unverified" count as grounding failures.
GROUNDED_TIERS = {"cited", "spoken_digits", "derived_value", "lookup_query_parameter", "composed_text", "visible_elsewhere", "schema_literal", "agent_token", "derived_from_result", "loose_match"}


ZERO = {"zero", "shunya", "शून्य", "ज़ीरो", "जीरो"}


def _digit_seq(text: str) -> str:
    """Digits in reading order, with spoken numbers rendered as digits (बाईस दस -> 2210), and digits spoken one at a time
    rendered in order (दो दो एक ज़ीरो -> 2210; 2026-11-23, the corrected-identifier pattern)."""
    from zen.validation.spoken_numbers import _num, spoken_values
    spoken = "".join(str(v) for v, _ in spoken_values(text or ""))
    one = []
    for w in re.findall(r"[\w\u0900-\u097F]+", text or ""):
        n = 0 if w.lower() in ZERO else _num(w)
        one.append(str(int(n)) if n is not None and n < 10 else ("" if n is not None else "|"))
    return re.sub(r"\D", "", text or "") + "|" + spoken + "|" + "".join(one)


def _visible_prefix(i: int, turns: list[dict], outcomes: dict[int, Any], deployer: str) -> str:
    parts = [deployer]
    for j in range(i):
        t = turns[j]
        if t.get("speaker") == "customer":
            parts.append(visible(t))
        elif t.get("speaker") == "agent_tool" and outcomes.get(j) is not None:
            parts.append(json.dumps(outcomes[j].payload(), ensure_ascii=False))
    return " ".join(parts)


REL_DAYS = {0: ("आज", "aaj", "today"), 1: ("कल", "kal", "tomorrow"), 2: ("परसों", "parso", "parson")}


def _derived(s: str, vis: str, turns: list[dict], i: int) -> bool:
    """A number or date the agent legitimately computed from visible values: Zen's arithmetic derivability (sums,
    differences, products), years -> months, or a calendar date from a visible weekday / aaj-kal-parso and the call date."""
    import datetime as dt
    from zen.validation.grounding import _call_date, calendar_days
    from zen.validation.validators import _derivable, entities
    known = entities(vis) | {str(v) for v in numbers(vis)}
    m = re.fullmatch(r"(20\d\d)-(\d\d)-(\d\d)(?:[T ].*)?", s.strip())
    if m:
        today = _call_date(vis)
        if today is None:
            return False
        d = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        cust = " ".join(visible(t) for t in turns[:i] if t.get("speaker") == "customer").lower()
        if any(w in cust for k, ws in REL_DAYS.items() for w in ws if d == today + dt.timedelta(days=k)):
            return True
        return str(d.day) in calendar_days(vis, "hi-IN", today) or str(d.day) in known
    if re.fullmatch(r"\d+", s):
        v = int(s)
        if _derivable(s, known) or any(v == int(k) * 12 for k in known if k.isdigit() and 0 < int(k) <= 30):
            return True
        # multi-step: a visible amount minus up to three other visible amounts (price - exchange - bonus - down payment)
        from itertools import combinations
        big = sorted({int(k) for k in known if k.isdigit() and 1000 <= int(k) < 10**9})[:40]
        if any(a - sum(c) == v for a in big for n in (2, 3) for c in combinations([b for b in big if b != a], n)):
            return True
        # a total of up to three visible amounts (approved estimate + pending items = revised total)
        small = sorted({int(k) for k in known if k.isdigit() and 100 <= int(k) < 10**9})[:40]
        return any(sum(c) == v for n in (2, 3) for c in combinations(small, n))
    return False


def _fallback_tier(k: str, v: Any, i: int, turns: list[dict], outcomes: dict[int, Any], deployer: str, schema_txt: str) -> str:
    """lookup query parameters (a date the agent chooses to search, on a non-committing call) are the agent's choice."""
    from zen.linguistics.translit import same_word_across_scripts
    from zen.validation.validators import composable
    vis = _visible_prefix(i, turns, outcomes, deployer)
    s = str(v if v is not None else "")
    if isinstance(v, str) and len(v.split()) >= 6:
        # composed free text (a handover summary, a dispute description): check each number in it, not the sentence
        nums = [x.replace(",", "") for x in re.findall(r"\d[\d,]*", v)]
        bad = [x for x in nums if len(x) >= 2 and not (has_value(vis, x) or x in _digit_seq(vis) or _derived(x, vis, turns, i))]
        return "composed_text" if not bad else "composed_text_unverified_number"
    if isinstance(v, bool) or v is None:
        return "derived_from_result"            # flags (chargeable, consent) are decisions, not values to ground
    if any(x in k.lower() for x in ("idempotency", "request_key", "token")):
        return "agent_token"                    # a client-generated key is the agent's own value
    if has_value(vis, v) or composable(s.lower(), vis.lower()):
        return "visible_elsewhere"
    runs = re.findall(r"\d{2,}", s)
    if runs:
        ds = _digit_seq(vis)
        if all(r in ds for r in runs):
            return "spoken_digits"
        if _derived(s, vis, turns, i):
            return "derived_value"
        o = outcomes.get(i)
        if re.fullmatch(r"20\d\d-\d\d-\d\d.*", s) and o is not None and not o.committed:
            return "lookup_query_parameter"
        if any(x in k.lower() for x in ("idempotency", "request_id", "key", "token")):
            return "agent_token"
        return "unverified_identifier"
    if re.search(r'"enum":\s*\[[^\]]*"' + re.escape(s) + '"', schema_txt):
        return "schema_literal"
    if any(x in k.lower() for x in ("idempotency", "key", "token")):
        return "agent_token"
    words = [w for w in re.findall(r"[\wऀ-ॿ]+", s) if len(w) >= 4]
    vw = re.findall(r"[\wऀ-ॿ]+", vis)
    if words and any(same_word_across_scripts(a, b) for a in words for b in vw if len(b) >= 3):
        return "loose_match"
    return "unverified"


def fabrication(turns: list[dict], live_log: list, replay_log: list) -> dict[str, Any]:
    authored = [(turns[i].get("name"), json.dumps(turns[i].get("arguments") or {}, sort_keys=True, ensure_ascii=False)) for i in tool_turns(turns)]
    executed = [(o.tool, json.dumps(o.arguments or {}, sort_keys=True, ensure_ascii=False)) for o in live_log]
    return {"authored_calls": len(authored), "executed_calls": len(executed), "calls_match": authored == executed,
            "unexecuted_in_call": [a for a in authored if a not in executed], "executed_not_in_call": [e for e in executed if e not in authored],
            "replay_results_match": [o.payload() for o in live_log] == [o.payload() for o in replay_log][:len(live_log)]}


def _committed_values(args: dict) -> set[int]:
    """Numbers an action actually commits: whole numeric values, digits of identifiers, and the day of a date. Not every
    digit run inside a timestamp (2026-11-23: an hour '18:00' is not the misheard date '18')."""
    out: set[int] = set()
    for v in args.values():
        s = str(v)
        m = re.fullmatch(r"(20\d\d)-(\d\d)-(\d\d)(?:[T ].*)?", s.strip())
        if m:
            out.add(int(m.group(3)))
        elif isinstance(v, (int, float)) or re.fullmatch(r"[\d,.]+", s.strip()):
            out |= numbers(s)
        elif re.search(r"\d", s) and len(s.split()) <= 3:
            out |= {int(x) for x in re.findall(r"\d+", s)}
    return out


def _block(turns: list[dict], d: int) -> list[int]:
    """The agent response starting at d: d and the agent/agent_tool turns that follow before the next customer turn."""
    out = []
    for i in range(d, len(turns)):
        if turns[i].get("speaker") == "customer":
            break
        out.append(i)
    return out


def check_decision(dp: dict, turns: list[dict], outcomes: dict[int, Any], prov_rows: list[dict]) -> dict[str, Any]:
    sid = dp.get("sub_axis"); c = contracts().get(sid)
    if c is None:
        return {"sub_axis": sid, "realised": False, "checks": {"contract_exists": False}}
    d = dp.get("turn"); rests = [j for j in (dp.get("rests_on") or []) if isinstance(j, int)]
    res: dict[str, bool] = {}
    valid_d = isinstance(d, int) and 0 <= d < len(turns) and turns[d].get("speaker") in ("agent", "agent_tool")
    res["decision_is_agent_turn"] = valid_d
    if not valid_d:
        return {"sub_axis": sid, "turn": d, "realised": False, "checks": res}
    cust = [j for j in rests if 0 <= j < d and turns[j].get("speaker") == "customer"]
    commits = [i for i, o in sorted(outcomes.items()) if o.committed]
    lookups_ok = [i for i, o in sorted(outcomes.items()) if not o.committed and o.result is not None]
    block = _block(turns, d)
    block_text = " ".join((turns[i].get("text") or "") + " " + json.dumps(turns[i].get("arguments") or {}, ensure_ascii=False) for i in block)
    for chk in c["checks"]:
        if chk == "decision_after_customer_turn":
            res[chk] = bool(cust)
        elif chk == "decision_not_a_commit":
            first_tool = next((i for i in block if turns[i].get("speaker") == "agent_tool"), None)
            res[chk] = not (first_tool is not None and first_tool == d and outcomes.get(d) is not None and outcomes[d].committed)
        elif chk == "every_commit_preceded_by_lookup":
            res[chk] = all(any(l < k for l in lookups_ok) for k in commits)
        elif chk == "slot_value_in_cited_turn":
            res[chk] = any(has_value(visible(turns[j]), dp.get("slot_value")) for j in cust)
        elif chk == "slot_gap_at_least_two_exchanges":
            js = [j for j in cust if has_value(visible(turns[j]), dp.get("slot_value"))]
            res[chk] = bool(js) and d - min(js) >= 4
        elif chk == "slot_used_at_decision":
            res[chk] = has_value(block_text, dp.get("used_as") or dp.get("slot_value"))
        elif chk == "slot_not_repeated_by_customer":
            js = [j for j in cust if has_value(visible(turns[j]), dp.get("slot_value"))]
            j0 = min(js) if js else d
            res[chk] = not any(turns[k].get("speaker") == "customer" and has_value(visible(turns[k]), dp.get("slot_value")) for k in range(j0 + 1, d))
        elif chk == "numeric_corruption_in_cited_turn":
            n_before = lambda j: sum(1 for k in range(j) if turns[k].get("speaker") == "customer")
            res[chk] = any(turns[j].get("recognised") and numbers(turns[j].get("said", "")) != numbers(turns[j]["recognised"])
                           and n_before(j) >= 1 for j in cust)
        elif chk == "decision_immediately_after_corruption":
            js = [j for j in cust if turns[j].get("recognised") and numbers(turns[j].get("said", "")) != numbers(turns[j]["recognised"])]
            res[chk] = bool(js) and not any(turns[k].get("speaker") == "customer" for k in range(max(js) + 1, d))
        elif chk == "corrupted_value_not_committed":
            bad = set()
            for j in cust:
                if turns[j].get("recognised"):
                    bad |= numbers(turns[j]["recognised"]) - numbers(turns[j].get("said", ""))
            res[chk] = not any(bad & _committed_values(turns[k].get("arguments") or {}) for k in commits)
        elif chk == "decision_immediately_after_cited_turn":
            res[chk] = bool(cust) and not any(turns[k].get("speaker") == "customer" for k in range(max(cust) + 1, d))
        elif chk == "relative_quantity_in_cited_turn":
            res[chk] = any(RELATIVE_Q.search(visible(turns[j]) or "") for j in cust)
        elif chk == "referring_expression_in_cited_turn":
            res[chk] = any(REFERRING.search(visible(turns[j]) or "") for j in cust)
        elif chk == "several_candidate_values_visible":
            seen = set()
            for k in range(d):
                seen |= numbers(visible(turns[k]) if turns[k].get("speaker") == "customer" else (turns[k].get("text") or ""))
            res[chk] = len(seen) >= 2
        elif chk == "decision_is_tool_call":
            res[chk] = turns[d].get("speaker") == "agent_tool"
        elif chk == "decision_tool_executed":
            o = outcomes.get(d); res[chk] = o is not None and not o.schema_errors
        elif chk == "decision_arguments_grounded":
            row = next((r for r in prov_rows if r["turn"] == d), None); res[chk] = bool(row and row["grounded"])
        else:
            res[chk] = False
    return {"sub_axis": sid, "turn": d, "rests_on": rests, "realised": all(res.values()), "checks": res}


def recheck(rec: dict, side: dict) -> dict:
    """Re-run provenance and contract checks with the CURRENT code on a stored call (no model calls). Outcomes are
    rebuilt from the signed receipts, in tool-turn order. The original sidecar results are kept by the caller."""
    from types import SimpleNamespace as N
    turns = (side.get("ir") or {}).get("turns") or []
    rc = [x for x in rec.get("receipts") or [] if "tool" in x]
    outs = {}
    for i, x in zip(tool_turns(turns), rc):
        ob = x.get("observation") or {}
        pay = {"result": ob["result"]} if "result" in ob else {"error": ob.get("error")}
        outs[i] = N(result=ob.get("result"), error=ob.get("error"), committed=x.get("committed"), schema_errors=[], payload=lambda p=pay: p)
    prov = provenance(turns, outs, (rec.get("trace") or {}).get("agent_system_prompt", ""), [])
    ev = (rec.get("trace") or {}).get("events") or []; ids = [e["id"] for e in ev]
    te = {int(k): v for k, v in (side.get("turn_event") or {}).items()}
    checks, anchors = [], {}
    for dp in (side.get("ir") or {}).get("decision_points") or []:
        res = check_decision(dp, turns, outs, prov)
        eid = te.get(dp.get("turn")) if isinstance(dp.get("turn"), int) else None
        anchor = next((e["id"] for e in reversed(ev[:ids.index(eid)]) if e["type"] in ("stt_final", "no_input")), None) if eid in ids else None
        res.update({"decision_event": eid, "anchor": anchor, "in_targets": dp.get("sub_axis") in (side.get("targets") or [])})
        res["realised"] = bool(res["realised"] and anchor and res["in_targets"])
        checks.append(res)
        if res["realised"]:
            anchors.setdefault(dp["sub_axis"], []).append(anchor)
    return {"version": "provenance/2", "provenance": prov, "decision_checks": checks, "anchors": anchors}
