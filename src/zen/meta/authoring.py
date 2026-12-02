"""meta-authoring/1: the authoring scripts' engine. A layer's items are proposed by an AUTHOR profile, validated against the layer's
schema by code (per field), checked by layer validators, then judged by a REVIEWER profile of a different family. Every attempt is
kept (retries get distinct ids and a reason); nothing is edited by hand.

Observability (M-META Part 3) reuses the existing stack: requests go through zen.providers Client (api_ledger.jsonl + live
`request` events with full prompts, raw output, stop reason, tokens, cost, latency); this module adds `meta_authoring`,
`meta_review` and `meta_alarm` events to the same live/events.jsonl and one authoring.jsonl record per attempt.

Alarms stop the run (AlarmStop) and are written before raising: schema failure > 20% on a template, reviewer rejection > 30% on
a layer, projected spend above the cap, or production text in an outgoing request. Family rules: author family != the agent
under test (google/Gemini), reviewer family != author family.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import yaml
from pydantic import ValidationError

from zen.live import events as LV
from zen.meta import validators as V
from zen.meta.schemas import LAYER_SCHEMAS
from zen.paths import CONFIGS

VERSION = "meta-authoring/1"
AGENT_FAMILY = "google"
SCHEMA_FAIL_MAX, REJECT_MAX, MIN_N = 0.20, 0.30, 5
MAX_ATTEMPTS = 3


class AlarmStop(Exception):
    def __init__(self, alarm: dict):
        super().__init__(f"{alarm['kind']}: {alarm['detail']}"); self.alarm = alarm


# ---- templates (prompt text is the TEMPLATE; content comes from the model) ---------------------------------------------------------
SYSTEM = ("Omit the 'prov' field; code adds provenance. You author metadata for a benchmark of voice agents in Indian automotive businesses. Output ONE JSON object matching the "
          "schema given, nothing else. Describe business situations from each speaker's own perspective, never scripts. Do not copy or "
          "imitate any real call. Use {slot} placeholders, never literal numbers, dates, cities, dealers, vehicle models or names, in "
          "situation templates.")
USER = {
    "coverage_map": "Review and complete this DRAFT row of the Indian automotive voice-call coverage map (built by code from our catalog and tool reconciliation): {ref}. Return the row with status (covered/partial/missing/out_of_scope), an estimated call-volume rank (1 = highest across Indian automotive voice calls), evidence entries (kind labelled_production | public_info | llm_proposal; for public_info name the kind of source, e.g. SIAM/IRDAI/RBI/industry reports, and say it is unverified if you cannot cite it), and the missing capabilities. Schema: {schema}",
    "domain": "Propose the automotive domain registry: entities, vehicle models with brand and variant ex-showroom prices, figure ranges for amounts, regulatory limits. Schema: {schema}",
    "use_cases": "Propose use case #{item} for Indian automotive voice agents (start set: dealer sales, dealer service, OEM customer care, finance/loans, insurance/renewal, roadside assistance, test drive/booking, delivery). Include direction, SOP, persona, policies, and the business purpose if outbound. Existing catalog reference: {ref}. Schema: {schema}",
    "tools": "Propose tool #{item} of a canonical, non-overlapping tool set (one capability per tool, a canonical (entity, operation, scope) tuple). Existing tools: {ref}. Schema: {schema}",
    "scenarios": "Propose scenario #{item}: business paths, branches and outcomes (resolved/declined/escalated/dropped); each outcome carries the caller's own private reason. Use case and tools: {ref}. Schema: {schema}",
    "situation_templates": "Propose the situation template for scenario {ref}: caller goal, context, private reason per outcome, agent brief. Slots only. Schema: {schema}",
    "unobserved_transitions": "Propose a plausible transition between two scenarios that production has not shown, with the customer's real reason, preconditions and direction. Scenarios: {ref}. Schema: {schema}",
    "deployments": "Propose agent deployment #{item}: business (brand, cities, hours), handled use cases and directions, a tool SUBSET, KB, policies, and the reason. Use cases/tools: {ref}. Schema: {schema}",
    "prompts": "Write the {ref} for a deployment. production_prompt: production style with behaviour rules. zen_prompt: same business facts and policies, no behavioural coaching. Schema: {schema}",
    "locale_phrasing": "Fill the locale pack fields for {ref}: fractions, gender agreement forms, cities with registration prefixes and dealers, colloquial slices, code-mix norms per use case. Schema: {schema}",
}
REVIEW_SYSTEM = ("You review benchmark metadata authored by another model. Reply with JSON {\"verdict\": \"accept\"|\"reject\", \"reasons\": [...], "
                 "\"semantic_overlaps\": [...], \"realism\": 1-5, \"regulatory_claims\": [...]}. verdict may also be \"needs_source\": use it (and list the claims) when the item states a regulatory, tax or policy-limit fact (GST, cess, IRDAI, third-party cover, RBI, road tax, registration charges) that you would otherwise judge from memory; never accept or reject such a fact from memory. realism: how plausible this is for a real Indian automotive business (5 = fully). Reject implausible business detail, scripted speech, literal values in templates, tools that "
                 "overlap in capability, and behavioural coaching in a zen_prompt.")


def parse_json(text: str):
    """STRICT (owner 2026-12-01, LES-036): exactly one JSON object, bare or inside one Markdown code fence. Zero objects, more than one,
    surrounding prose or truncation -> json.JSONDecodeError (the caller retries with a distinct id; a verdict is never inferred)."""
    t = (text or "").strip()
    m = re.fullmatch(r"```(?:json|JSON)?[ \t]*\n(.*)\n?```", t, re.S)
    if m: t = m.group(1).strip()
    obj = json.loads(t)                      # raises on prose, truncation, or extra data (a second object)
    if not isinstance(obj, dict): raise json.JSONDecodeError("not a single JSON object", t, 0)
    return obj


def review_problems(v: dict) -> list[str]:
    """schema of a review verdict; any problem makes the review unparseable (retry), never a reject."""
    out = []
    if v.get("verdict") not in ("accept", "reject", "needs_source"): out.append("verdict must be accept|reject|needs_source")
    if v.get("verdict") == "needs_source" and not v.get("regulatory_claims"): out.append("needs_source must list regulatory_claims")
    if not isinstance(v.get("reasons", []), list): out.append("reasons must be a list")
    r = v.get("realism")
    if not (isinstance(r, int) and not isinstance(r, bool) and 1 <= r <= 5): out.append("realism must be an integer 1-5")
    if not isinstance(v.get("semantic_overlaps", []), list): out.append("semantic_overlaps must be a list")
    return out


# LES-038/039: every rule code enforces beyond the JSON schema is stated to the author (never hidden).
LAYER_RULES = {
    "tools": ["canonical = [entity, operation, scope]; operation is one of read|create|update|cancel|quote|dispatch|escalate|list",
              "each key of returns has a type that is EXACTLY one of: id, ref, date, price, amount, int, bool, slots, registration, model, or enum:a|b (one or more options); nothing else is generated (no str, no prose, no formats, no lists of objects)",
              "an amount is an 'amount' field named exactly one of the domain's figure ranges (the request lists them); a vehicle price is a 'price' field; 'int' is a small count",
              "a param of type 'ref' must set depends_on to the tool that returns it, and only a ref param has depends_on"],
    "scenarios": ["every step of kind tool_call or inform_result must name a tool, and that tool must be in the scenario's tools list",
                  "offer_options steps need options >= 2",
                  "requires and on_error may only name step ids that exist in the SAME path",
                  "step ids are unique within a path; path.outcomes must name outcome ids of this scenario",
                  "outcomes must include at least one 'resolved' and one 'declined'",
                  "ONE PATH PER OUTCOME: every outcome has exactly one path and every path lists exactly one outcome; path.exits maps that outcome to the step where it is settled (the branch's last action: a transfer, callback or goal action, never the close); the path's LAST step is its only close step, it comes after the exit and lists it in requires; nothing but the close follows the exit",
                  "requires may only name EARLIER steps of the same path; a declined, escalated or dropped path's exit must not depend (through requires) on a confirm step or a commitment step, because that caller never commits",
                  "on_error names either an earlier step with loop: true (retry) or a LATER step that does not require the failed step or anything after it; on_error belongs only on tool_call steps",
                  "no literal figures in outcome texts; a figure the agent states comes from a tool result or a record, and `compares` fields are returned by a tool called earlier on the path",
                  "outcome.requires_tools lists the action tools that outcome promises; each is called by a tool_call step at or before the exit",
                  "every tool in the scenario's tools list is called by some tool_call step",
                  "inform_result of a tool comes after a tool_call of it, and after verify_identity when the path verifies identity",
                  "a slot in reuses was captured in the slots of an earlier step of the same path, or is listed in record_slots; an OTP is never reused",
                  "record_slots lists values already on the agent's screen when the call starts, by these exact names: on an inbound call only caller_id; on an outbound call customer, phone, vehicle, registration, customer_id and the *_id key of a record that a path tool reads by or takes from records (such as job_card_id); anything else fails compilation; no ask_slot step asks the caller for them",
                  "there is no greeting step kind: the greeting is implicit, a path's first step is its first business step and is never a close",
                  "situation_template is the template's id string exactly as given in the request, never the template's text"],
    "situation_templates": ["no literal numbers, dates, weekday or month names, cities, dealers, vehicle models or person names; use {slots}",
                            "slots are {name} or {entity.field}, lower_snake_case"],
    "deployments": ["tools is a subset of the canonical tool set, never all of it"],
    "prompts": ["the zen_prompt has no behavioural coaching (silence, interruption, escalation, read-back, brevity, TTS numbers, language rules)",
                "both prompts carry identical business_facts and policies lists"],
    "*": [],
}
REG_RULE = "regulatory, tax and policy-limit facts (GST, cess, IRDAI, third-party cover, RBI, road tax, registration charges) are never stated as literals"


def fact_rule(facts: dict | None = None) -> str:
    """LES-046: name the approved fact ids, or say there are none; never show a placeholder an author could copy literally."""
    ok = {k: f for k, f in (load_facts() if facts is None else facts).items() if f.status == "approved"}
    if not ok:
        return REG_RULE + ". No approved sourced fact exists yet: write NO such figure, rate or limit and NO fact reference."
    listed = "; ".join("{fact:%s} = %s" % (k, f.key) for k, f in sorted(ok.items()))
    return REG_RULE + ": refer to an approved sourced fact by copying one of these exactly: " + listed


def rules_text(layer: str) -> str:
    rs = LAYER_RULES.get(layer, []) + LAYER_RULES["*"] + [fact_rule()]
    if layer in ("prompts", "deployments"):              # owner: the exact script convention in the agent register of BOTH prompts
        from zen.meta.script_convention import convention_text
        rs += [f"agent_register[{loc}].script and both prompt texts contain verbatim: {convention_text(loc)}" for loc in ("hi-IN", "ta-IN", "en-IN")]
    return "\nRules checked by code (an item breaking any is rejected):\n" + "\n".join(f"- {r}" for r in rs)


def template_id(layer: str) -> str:
    h = hashlib.sha256((SYSTEM + USER[layer] + rules_text(layer)).encode()).hexdigest()[:12]
    return f"meta-{layer}@2#{h}"


# ---- families ------------------------------------------------------------------------------------------------------------------------
def family(profile: str) -> str:
    p = (yaml.safe_load((CONFIGS / "providers/profiles.yaml").read_text())["profiles"]).get(profile) or {}
    if p.get("family"): return p["family"]
    m = str(p.get("model") or profile).lower()
    for k, f in (("gemini", "google"), ("claude", "anthropic"), ("deepseek", "deepseek"), ("gpt", "openai"), ("qwen", "alibaba")):
        if k in m: return f
    return "unknown"


def check_families(author: str, reviewer: str) -> list[str]:
    a, r = family(author), family(reviewer); out = []
    if a == AGENT_FAMILY: out.append(f"author {author} is the agent-under-test family ({a})")
    if a == r: out.append(f"reviewer {reviewer} is the author's family ({a})")
    if "unknown" in (a, r): out.append(f"unknown family (author {a}, reviewer {r})")
    return out


# ---- per-field schema results -----------------------------------------------------------------------------------------------------------
def schema_check(layer: str, obj: Any) -> tuple[bool, list[dict]]:
    try:
        LAYER_SCHEMAS[layer].model_validate(obj); return True, []
    except ValidationError as e:
        return False, [{"field": ".".join(map(str, x["loc"])), "error": x["msg"]} for x in e.errors()]


FACTS_PATH = Path(__file__).resolve().parents[3] / "registries/meta/sourced_facts.jsonl"


def load_facts(p: Path = FACTS_PATH) -> dict:
    from zen.meta.schemas import SourcedFact
    if not p.exists(): return {}
    return {f.id: f for f in (SourcedFact.model_validate(json.loads(l)) for l in p.read_text().splitlines() if l.strip())}


def layer_checks(layer: str, obj: dict, ctx: dict) -> list[str]:
    from zen.meta.schemas import SituationTemplate, PromptVersion
    reg = V.regulatory_fact_problems(obj, ctx["facts"] if "facts" in ctx else load_facts(), layer)   # A6: every layer
    if reg: return reg
    if layer == "tools":
        from zen.meta.schemas import ToolSpec
        names = set(ctx.get("figure_names") or []) - {"default"} if "default" not in (ctx.get("figure_names") or []) else set()   # a "default" range accepts any amount name
        bad = [f"{obj.get('name')}.{f}: amount field must be named one of {sorted(names)}" for f, k in (obj.get("returns") or {}).items() if k == "amount" and names and f not in names]
        if bad: return bad
    if layer == "scenarios" and ctx.get("tools"):
        from zen.meta.schemas import Scenario
        fp = V.figure_problems(Scenario.model_validate(obj), ctx["tools"])
        if fp: return fp
    if layer == "situation_templates": return V.literal_leaks(SituationTemplate.model_validate(obj), ctx.get("gazetteer") or {})
    if layer == "prompts" and obj.get("kind") == "zen_prompt": return [f"behavioural instruction: {k}" for k in V.behavioural_instructions(obj.get("text", ""))]
    return []


@dataclass
class Run:
    layer: str
    author: str
    reviewer: str
    run_dir: Path
    cap_usd: float
    n_items: int
    refs: list[str] = field(default_factory=list)
    mock_mode: str | None = None
    review_mode: str | None = None
    privacy_check: Callable[[str], list] | None = None
    ctx: dict = field(default_factory=dict)
    projector: Callable[[], tuple[float, float, float]] | None = None   # () -> (spent, projected, cap) across a multi-run pilot
    second_reviewer: str | None = None      # owner option 2 (2026-12-01): realism needs this second model's agreement too
    records: list[dict] = field(default_factory=list)
    id_suffix: str = ""                      # distinct item/request ids for a revision round (every attempt is kept)
    item_offset: int = 0                     # position of this run's first item within its layer (one run per item keeps unique ids)
    expect: list[dict] = field(default_factory=list)    # per item: {"fields": {k: v}, "allowed_tools": [...]} checked by code


def expectation_problems(obj: dict, exp: dict) -> list[str]:
    out = [f"{k} must be exactly {v!r}" for k, v in (exp.get("fields") or {}).items() if obj.get(k) != v]
    if exp.get("allowed_tools"):
        out += [f"unknown tool {t}; use only {exp['allowed_tools']}" for t in obj.get("tools") or [] if t not in exp["allowed_tools"]]
    out += [f"text of the item must contain verbatim: {s}" for s in exp.get("text_contains") or [] if s not in str(obj.get("text") or "")]
    return out


def _privacy(run: Run, text: str) -> list:
    if run.privacy_check is not None: return run.privacy_check(text)
    from zen.privacy.prod_index import index
    return index().guard_hits(text)


def _alarm(run: Run, kind: str, detail: str, **kw) -> None:
    a = {"kind": kind, "detail": detail, "layer": run.layer, "ts": time.time(), **kw}
    with open(run.run_dir / "alarms.jsonl", "a") as f: f.write(json.dumps(a) + "\n")
    LV.emit("meta_alarm", "engine", a)
    raise AlarmStop(a)


def _spent(run: Run) -> float:
    p = run.run_dir / "api_ledger.jsonl"
    return sum(float(json.loads(l).get("cost_usd") or 0) for l in p.read_text().splitlines() if l.strip()) if p.exists() else 0.0


def check_alarms(run: Run, done: int) -> None:
    tid = template_id(run.layer)
    att = [r for r in run.records if r["template"] == tid and r["role"] == "author"]
    if len(att) >= MIN_N:
        rate = sum(1 for r in att if not r["schema_ok"]) / len(att)
        if rate > SCHEMA_FAIL_MAX: _alarm(run, "schema_failure_rate", f"{rate:.0%} of {len(att)} attempts on {tid}", rate=rate)
    rev = [r for r in run.records if r["role"] == "reviewer" and r.get("verdict") in ("accept", "reject")]   # unparseable / needs_source never count
    if run.second_reviewer:                  # option 2: rejection = not accepted by BOTH reviewers (only items with both verdicts parsed)
        items = {r["item_id"] for r in run.records if r["role"] == "reviewer2" and r.get("verdict") in ("accept", "reject")}
        items &= {r["item_id"] for r in rev}
        rev = [{"verdict": "reject" if any(x.get("verdict") == "reject" for x in run.records if x["item_id"] == it and x["role"] in ("reviewer", "reviewer2")) else "accept"}
               for it in sorted(items)]
    if len(rev) >= MIN_N:
        rr = sum(1 for r in rev if r["verdict"] == "reject") / len(rev)
        if rr > REJECT_MAX: _alarm(run, "reviewer_rejection_rate", f"{rr:.0%} of {len(rev)} reviews on layer {run.layer}", rate=rr)
    if run.projector is not None:
        sp, proj, cap = run.projector()
        if proj > cap: _alarm(run, "projection_over_cap", f"projected ${proj:.4f} > cap ${cap:.4f} (pilot-wide)", projected=proj, spent=sp)
        return
    sp = _spent(run)
    if done:
        proj = sp + sp / done * (run.n_items - done)
        if proj > run.cap_usd: _alarm(run, "projection_over_cap", f"projected ${proj:.4f} > cap ${run.cap_usd:.4f}", projected=proj, spent=sp)


async def _one(run: Run, client, role: str, rid: str, system: str, user: str, meta: dict) -> tuple[Any, dict]:
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    hits = _privacy(run, system + "\n" + user)
    if hits: _alarm(run, "production_text_in_request", f"{len(hits)} production-derived string(s) in {rid}; not sent", request=rid)
    req = LLMRequest(system=system, messages=[Message(role="user", content=user)], stage=f"meta_{role}", max_tokens=8000, seed=meta.get("seed"),
                     metadata={**meta, "ref": rid, "trace": rid})
    t0 = time.time(); resp = await client.complete(req)
    return resp, {"latency_s": round(time.time() - t0, 3)}


async def run_layer(run: Run) -> list[dict]:
    from zen.providers.base import make_client
    fam = check_families(run.author, run.reviewer)
    if fam: raise ValueError("; ".join(fam))
    run.run_dir.mkdir(parents=True, exist_ok=True); LV.set_run(run.run_dir)
    led = run.run_dir / "api_ledger.jsonl"
    ac = make_client(run.author, ledger_path=led, cache=False); rc = make_client(run.reviewer, ledger_path=led, cache=False)
    tid = template_id(run.layer); out = []
    from zen.fixtures import meta_mocks as MM
    schema = json.dumps(LAYER_SCHEMAS[run.layer].model_json_schema())[:6000]
    for i in range(run.n_items):
        ref = run.refs[i] if i < len(run.refs) else (run.refs[0] if run.refs else "-")
        user = USER[run.layer].format(item=i + 1, ref=ref, schema=schema) + rules_text(run.layer)
        retry_reason = None; item_id = f"{run.layer}-{run.item_offset+i+1:03d}{run.id_suffix}"
        for a in range(1, MAX_ATTEMPTS + 1):
            rid = f"{item_id}-R{a}"
            resp, extra = await _one(run, ac, "author", rid, SYSTEM, user + (f"\nPrevious attempt failed: {retry_reason}" if retry_reason else ""),
                                     {"layer": run.layer, "item": run.item_offset + i, "mock_mode": run.mock_mode, "seed": i * 10 + a})
            raw = resp.text or ""; finish = (resp.raw or {}).get("stop_reason") or (resp.raw or {}).get("finish_reason")
            parsed, ok, fields, problems = None, False, [], []
            if not raw.strip(): problems = ["empty output"]
            else:
                try: parsed = parse_json(raw)
                except json.JSONDecodeError as e: problems = [f"unparseable JSON: {e.msg}"]
            if parsed is not None:
                if isinstance(parsed, dict):        # provenance is written by code, never by the model
                    parsed["prov"] = {"status": "mock"} if run.author.startswith("mock") else {"status": "proposed"}
                ok, fields = schema_check(run.layer, parsed)
                if ok: problems = layer_checks(run.layer, parsed, run.ctx) + (expectation_problems(parsed, run.expect[i]) if i < len(run.expect) else []); ok = not problems
            rec = {"id": rid, "item_id": item_id, "attempt": a, "role": "author", "layer": run.layer, "template": tid, "profile": run.author,
                   "family": family(run.author), "system": SYSTEM, "user": user, "input_refs": [ref], "raw_output": raw, "parsed": parsed,
                   "stop_reason": finish, "truncated": finish in ("max_tokens", "length"), "refusal": finish == "refusal", "empty": not raw.strip(),
                   "schema_ok": ok, "schema_fields": fields, "problems": problems, "retry_reason": retry_reason, "served_model": resp.model,
                   "usage": {"in": resp.usage.input_tokens, "out": resp.usage.output_tokens, "cached": resp.usage.cached_tokens,
                             "reasoning": resp.usage.reasoning_tokens, "cost_usd": resp.usage.cost_usd, "estimated": resp.raw.get("mock", False)}, **extra}
            run.records.append(rec); _write(run, rec); LV.emit("meta_authoring", "planner", rec)
            if ok: break
            retry_reason = "; ".join(problems or [f"{f['field']}: {f['error']}" for f in fields])[:1200]
            check_alarms(run, i)
        if not ok:
            out.append({"item_id": item_id, "status": "failed"}); check_alarms(run, i + 1); continue
        rv_user = json.dumps({"layer": run.layer, "item": parsed}, ensure_ascii=False)
        async def review(role: str, profile: str, client, suffix: str, first: dict | None = None):
            """up to MAX_ATTEMPTS, each with a distinct id; returns (verdict | None, last record). Unparseable -> retry, never a verdict."""
            last = None; reason = None
            for ra in range(1, MAX_ATTEMPTS + 1):
                rid = f"{item_id}-{suffix}-R{ra}"
                resp, ex = await _one(run, client, role, rid, REVIEW_SYSTEM, rv_user + (f"\nPrevious reply was not usable: {reason}. Reply with exactly one JSON object." if reason else ""),
                                      {"layer": run.layer, "item": run.item_offset + i, "mock_mode": run.review_mode})
                v, probs = None, []
                try: v = parse_json(resp.text); probs = review_problems(v)
                except json.JSONDecodeError as e: probs = [f"unparseable: {e.msg}"]
                rec = {"id": rid, "item_id": item_id, "role": role, "attempt": ra, "layer": run.layer, "template": "meta-review@1", "profile": profile,
                       "family": family(profile), "system": REVIEW_SYSTEM, "user": rv_user, "raw_output": resp.text, "parse_ok": not probs,
                       "parse_problems": probs, "retry_reason": reason, "verdict": v.get("verdict") if v and not probs else None,
                       "reasons": (v or {}).get("reasons", []) if not probs else [], "semantic_overlaps": (v or {}).get("semantic_overlaps", []) if not probs else [],
                       "regulatory_claims": (v or {}).get("regulatory_claims", []) if not probs else [],
                       "realism": (v or {}).get("realism") if not probs else None, "served_model": resp.model,
                       **({"disagrees_with_first": bool(first) and not probs and v.get("verdict") != first.get("verdict")} if role == "reviewer2" else {}),
                       "usage": {"in": resp.usage.input_tokens, "out": resp.usage.output_tokens, "cost_usd": resp.usage.cost_usd}, **ex}
                run.records.append(rec); _write(run, rec); LV.emit("meta_review", "audit", rec); last = rec
                if not probs: return v, rec
                reason = "; ".join(probs)[:300]
            return None, last
        rv, rrec = await review("reviewer", run.reviewer, rc, "REV")
        accept = bool(rv) and rv.get("verdict") == "accept"; review_failed = rv is None
        if run.second_reviewer:              # option 2: the first reviewer's verdict is advisory; both must accept
            sc = make_client(run.second_reviewer, ledger_path=led, cache=False)
            sv, srec = await review("reviewer2", run.second_reviewer, sc, "REV2", rv)
            accept = accept and bool(sv) and sv.get("verdict") == "accept"; review_failed = review_failed or sv is None
        needs_src = any((x or {}).get("verdict") == "needs_source" for x in ([rv] + ([sv] if run.second_reviewer else [])))   # A6: neither accept nor reject
        status = "mock" if run.author.startswith("mock") else ("review_failed" if review_failed else "needs_source" if needs_src else "reviewed" if accept else "rejected")
        prov = {"status": status, "version": 1, "template": tid, "request_ids": [r["id"] for r in run.records if r["item_id"] == item_id],
                "reviewer": [{"request_id": rrec["id"], "profile": run.reviewer, "family": rrec["family"], "verdict": rrec["verdict"], "reasons": rrec["reasons"]}]}
        item = {**parsed, "prov": prov} if run.layer != "locale_phrasing" else {**{k: v for k, v in parsed.items() if k != "prov"}, "_prov": prov}   # LES-047: the stale "proposed" prov must not shadow the reviewed status
        out.append({"item_id": item_id, "status": status, "item": item}); _write(run, {"registry_item": item_id, "layer": run.layer, "item": item}, "registry.jsonl")
        check_alarms(run, i + 1)
    return out


def _write(run: Run, rec: dict, name: str = "authoring.jsonl") -> None:
    with open(run.run_dir / name, "a", encoding="utf-8") as f: f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")


def run_sync(run: Run) -> list[dict]:
    """runs one layer; the live run directory is restored afterwards so nothing leaks into later work (the amendment-17 lesson)."""
    prev = LV.run_dir() if LV._dir.get() is not None else None
    try:
        return asyncio.run(run_layer(run))
    finally:
        LV._dir.set(prev)


# ---- lineage ---------------------------------------------------------------------------------------------------------------------------
def lineage(run_dirs: list[Path], approvals: dict[str, dict] | None = None) -> dict[str, list[dict]]:
    """item key -> versions [{run, version, request_ids, reviewer, approval, sha, diff_from_previous}] across runs."""
    import difflib
    out: dict[str, list[dict]] = {}
    for d in run_dirs:
        p = Path(d) / "registry.jsonl"
        if not p.exists(): continue
        for l in p.read_text().splitlines():
            r = json.loads(l); it = r["item"]; key = f"{r['layer']}:{it.get('id') or it.get('name') or it.get('locale') or r['registry_item']}"
            body = json.dumps({k: v for k, v in it.items() if k not in ("prov", "_prov")}, ensure_ascii=False, indent=1, sort_keys=True)
            prev = out.get(key, [])
            diff = "".join(difflib.unified_diff(prev[-1]["body"].splitlines(True), body.splitlines(True), "previous", "this")) if prev else ""
            pv = it.get("prov") or it.get("_prov") or {}
            prev.append({"run": str(d), "version": len(prev) + 1, "request_ids": pv.get("request_ids", []), "reviewer": pv.get("reviewer", []),
                         "approval": (approvals or {}).get(key), "sha": hashlib.sha256(body.encode()).hexdigest()[:16], "body": body, "diff_from_previous": diff})
            out[key] = prev
    return out
