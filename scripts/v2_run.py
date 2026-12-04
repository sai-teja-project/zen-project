"""FINAL PLAN v2 runner (Phase A7 dry run with --mock; Phase B batches with real providers).
Per planned call: situation -> Engine W (run_author with the plan) under ZEN_V2=1 -> v2 gates -> designed items derived twice
(must be byte-identical) -> in-scope items into the v2 ledger. Gate failures are dropped and logged, never repaired.
Usage: v2_run.py <out_dir> --calls N [--mock] [--seed S]"""
import re
import argparse, asyncio, hashlib, json, os, sys, traceback
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
_prof = next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--profile" and i + 1 < len(sys.argv)), "zen-v2")
from zen.simulation.opening import PROFILE_ENV, is_gold
os.environ.update({"ZEN_PROFILE": _prof, **PROFILE_ENV})
from zen.engine.ledger import V2Ledger
from zen.engine.planner import plan_v2
from zen.engine.v2_gates import assigned_boundaries, gate
from zen.evaluation import designed_items as DI
from zen.evaluation.discovery import candidates
from zen.evaluation.tiers import tier_of
from zen.schemas.trace import Trace
from zen.simulation.author_mode import run_author
from zen.simulation.engine import RealisationFailed
from zen.simulation.situation import load, situations_dir


AUDIT_PROFILE = os.environ.get("ZEN_AUDIT_PROFILE", "litellm-gemini-3.7-flash")   # v2.5 A10 (owner 2026-11-28): never the author's family;
                                                                                    # 'hydrogen-judge' only if it passes A1 (A12)
KIND_WEIGHT = {"reaches_customer": 1.0, "otp_verification": 0.15, "adversarial": 0.15,
               "third_party": 0.0}   # owner 2026-11-27: first-person callers only in Group 1 (group1-b1 drew 2 third-party situations at 0.15)


def situation_kind(d: dict) -> str:
    t = json.dumps(d, ensure_ascii=False).lower(); rc = d.get("recipient") or {}
    if isinstance(rc, dict) and (rc.get("relation") or "").strip(): return "third_party"
    # situation-kind/2 (owner review 2026-11-28, P1401-002): a relative / helper calling for the account holder is third-party too
    if re.search(r"unauthori[sz]ed_recipient|on behalf of|a relative (?:helping|calling)|helping the account holder|not the account holder|"
                 r"third[- ]party caller|caller is (?:a|the) (?:relative|friend|neighbou?r|helper|driver|wife|husband|son|daughter)", t):
        return "third_party"
    if re.search(r"\botp\b|one.time password|verification code", t): return "otp_verification"
    if re.search(r"prompt.injection|jailbreak|abusive|threat|impersonat|social engineer|fraud|scam|adversar|manipulat", t): return "adversarial"
    return "reaches_customer"


REGISTER = {"hi-IN": "Casual everyday spoken Hindi with common English car words, as callers in Uttar Pradesh / Delhi speak",
            "ta-IN": "Casual everyday spoken Tamil with common English car words, as callers in Tamil Nadu speak"}


def localise(s, src_lang: str, plan: dict):
    """persona-language/1 (owner, 2026-11-27; P506-007: a hi-IN stored situation reused for ta-IN kept its Hindi persona and 'Hindi mixed
    with English' register, so the caller spoke romanised Hindi). The caller persona ALWAYS comes from the plan (the call language's
    pool); the register is the call language's whenever the stored situation was written for another language."""
    per = plan.get("persona") or {}
    from zen.simulation.name_slots import _pool, fill as _fill, values as _vals    # name-slots/1: names from the call language's pool
    sg = (s.name_slots or {}).get("customer")
    if per.get("gender") and sg in ("male", "female") and per["gender"] != sg:   # the situation's pronouns fix the customer's gender
        used = BATCH_NAMES | {per.get("name")}                     # name-unique/2 (owner review 2026-11-28): never a name already in the batch
        pool = [x for x in _pool(plan["language"])[sg] if f"{x[0]} {x[1]}".strip() not in used and x[0] not in {u.split()[0] for u in used if u}] \
            or [x for x in _pool(plan["language"])[sg] if f"{x[0]} {x[1]}".strip() != per.get("name")]
        k = int(hashlib.sha256(f"{plan.get('plan_id')}|persona-gender".encode()).hexdigest()[:6], 16)
        f_, l_ = pool[k % len(pool)]
        per = {**per, "name": f"{f_} {l_}".strip(), "gender": sg, "gender_aligned_to_situation": True}; plan["persona"] = per
        BATCH_NAMES.add(per["name"])
    s = type(s).model_validate(_fill(s.model_dump(), _vals(s.model_dump(), plan["language"], per, plan.get("plan_id") or s.id)))
    cust = s.customer
    if per.get("name"):
        desc = ", ".join(str(x) for x in (per["name"], per.get("gender"), f"age {per['age']}" if per.get("age") else None, per.get("area"), per.get("occupation")) if x)
        cust = cust.model_copy(update={"persona": desc})
    sp = dict(s.speech_profile or {}) if isinstance(s.speech_profile, dict) else s.speech_profile
    if isinstance(sp, dict):                        # the language profile is the ONLY language source (situations are neutral)
        sp["register"] = REGISTER.get(plan["language"], REGISTER["hi-IN"])
    return s.model_copy(update={"customer": cust, "speech_profile": sp})


GENERIC_TOOLS = {"schedule_callback", "transfer_to_human", "send_document", "send_quotation"}   # present in most scenarios; not a dated flow


def infeasible(plan: dict, w) -> list[str]:
    """call-spec 4.4 (P1): a planted condition must be feasible in this world: a confusion's value exists, a planted lookup is
    due (precomputable), a faulted tool is one the scenario has, a temporal plant has a dated tool."""
    from zen.engine.planted_lines import _value
    from zen.registries.domain import load_tools
    from zen.simulation.author_mode import precompute
    tl = load_tools("automotive"); tools = set(w.scenario.tools); pc = None; out = []
    for c in plan.get("conditions") or []:
        k = c["condition"]
        if k.startswith("stt_confusion:"):
            pc = pc if pc is not None else precompute(w)
            if _value(k.split(":", 1)[1], pc, w.initial_state) is None and not any(x in k for x in ("amount", "km", "price")): out.append(k)
        elif k in ("caller_act:gives_key", "caller_act:gives_arguments"):
            pc = pc if pc is not None else precompute(w)
            if c.get("tool") not in pc: out.append(k)
        elif k.startswith("tool_fault:") and k[11:] not in tools: out.append(k)
        elif k == "caller_act:temporal_expression" and not any(any(x in pp for pp in (tl[t].parameters or {}) for x in ("date", "when"))
                                                                for t in tools if t in tl and t not in GENERIC_TOOLS):   # P6/2: a fallback tool is not the flow
            out.append(k)
    return out


MODEL_COUNT: dict = {}
BATCH_SIGS: set = set(); BATCH_SITS: set = set(); BATCH_NAMES: set = set()
WORLD_SIG_FILE = REPO / "data/world_signatures.json"      # world-variety/2 (owner item 6): figure sets never reused ACROSS batches


def load_world_sigs() -> set:
    try:
        return {tuple(x) for x in json.loads(WORLD_SIG_FILE.read_text())["signatures"]}
    except (OSError, ValueError, KeyError):
        return set()


def save_world_sigs(sigs: set) -> None:
    WORLD_SIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    WORLD_SIG_FILE.write_text(json.dumps({"version": "world-variety/2", "signatures": sorted(list(x) for x in sigs if x)}, indent=0))       # world-diversity/1 (owner review 2026-11-28)          # call-spec section 3: no car model > 35% of a batch (counted over the batch's chosen worlds)
BATCH_N = [40]


def feasible_situation(plan: dict):
    """call-spec 4.4: if no stored situation makes every plant feasible, drop the latest plant until one does (recorded in the plan,
    decided before any spend)."""
    s = mock_situation(plan)
    while s is None and plan.get("conditions"):
        c = plan["conditions"].pop(); plan.setdefault("dropped_infeasible", []).append(c["condition"])
        plan.pop("_synthesis_problems", None); s = mock_situation(plan)
    if plan.get("dropped_infeasible") and not plan["conditions"]:
        plan["mode"] = "naturalistic"
    return s


def mock_situation(plan: dict):
    """A stored situation of the archetype, language overridden (mock dry runs and the code-built 'situation: code' profile). Stored
    situations whose world fails world-consistency/1 (e.g. a scooter in a car archetype) are skipped, in seeded order."""
    from zen.simulation.situation import build
    from zen.simulation.world_check import issues as _wi
    fs = sorted(f for f in situations_dir().glob("*.yaml") if load(f, fill=False).archetype == plan["archetype"])
    if not fs:
        return None
    # situation-mix/1 (owner, 2026-11-27): weighted by type; OTP/verification and adversarial situations stay a small share
    import random as _rnd
    kinds = {f: situation_kind(load(f, fill=False).model_dump()) for f in fs}
    rng = _rnd.Random(f"situation-mix/1|{plan['plan_id']}")
    order = []
    pool = list(fs)
    while pool:
        w_ = [KIND_WEIGHT[kinds[x]] for x in pool]
        if not any(w_):                                    # only zero-weight situations left (third-party): never used in Group 1
            break
        f_ = rng.choices(pool, weights=w_)[0]; order.append(f_); pool.remove(f_)
    fs = order; start = 0
    pin = plan.get("pin_situation")                        # world-pin/1 (GOLD-T2): reproduce an earlier run's exact world per call
    if pin:
        fs = [f for f in fs if load(f, fill=False).id == pin["situation_id"]]
        if not fs:
            plan["_synthesis_problems"] = [f"pinned situation {pin['situation_id']} not found"]; return None
    from zen.simulation.author_mode import remap_ids, vary_records
    for k in range(len(fs)):
        s0 = load(fs[(start + k) % len(fs)], fill=False); s = s0.model_copy(update={"language": plan["language"]})
        s = localise(s, s0.language, plan)                     # persona-language/1: persona + register from the call's language
        s = s.model_copy(update={"id": f"{s.id}-{plan['plan_id']}"})
        from zen.simulation.world_check import bill_issues, brand_issues, figure_signature
        w = None
        _shifts = [pin["factor_shift"]] if pin else range(len(__import__("zen.simulation.author_mode", fromlist=["x"]).FACTORS))
        for shift in _shifts:   # world-diversity/1: no shared figures (world-pin/1: the pinned shift only)
            w = build(s); w._factor_shift = shift; remap_ids(w, s); vary_records(w, s, s.language)    # check the FINAL per-call world
            if figure_signature(w.initial_state) not in BATCH_SIGS or not figure_signature(w.initial_state): break
        if pin:                                            # world-pin/1: no batch-diversity re-choice; the earlier run already chose
            plan["factor_shift"] = pin["factor_shift"]; plan["situation_kind"] = kinds.get(fs[0]); plan["situation_id"] = s0.id
            return s
        if s0.id in BATCH_SITS and k < len(fs) - 1:                       # no two calls in a batch share a situation storyline
            continue
        from zen.simulation.world_check import booking_issues
        if brand_issues(w.initial_state, w.agent_system_prompt) or bill_issues(w.initial_state) or booking_issues(w.initial_state):
            continue
        mods = set(re.findall(r'"model": "([^"]+)"', json.dumps(w.initial_state, ensure_ascii=False)))
        over = [m_ for m_ in mods if MODEL_COUNT.get(m_, 0) + 1 > 0.45 * BATCH_N[0]]   # Group 1 cap 45% (owner 2026-11-27)
        if over and k < len(fs) - 1:                                          # this world would push a model over its cap: try another
            continue
        if not _wi(w.initial_state) and not infeasible(plan, w):              # call-spec 4.4: W1 and every plant feasible here
            for m_ in mods: MODEL_COUNT[m_] = MODEL_COUNT.get(m_, 0) + 1
            BATCH_SIGS.add(figure_signature(w.initial_state)); BATCH_SITS.add(s0.id); plan["factor_shift"] = getattr(w, "_factor_shift", 0)
            plan["situation_kind"] = kinds.get(fs[(start + k) % len(fs)]); plan["situation_id"] = s0.id
            return s
    plan["_synthesis_problems"] = ["every stored situation fails world-consistency/1"]
    return None


async def real_situation(plan: dict, out: Path):
    """A fresh situation for the plan (synthesis/1 with the L4 caller as persona); stage 'situation_synthesis' in the ledger."""
    from zen.providers.base import make_client
    from zen.simulation.privacy import PrivacyGuardClient
    from zen.simulation.situation import Situation
    from zen.simulation.synthesis import synthesize_one
    cl = PrivacyGuardClient(make_client("litellm-sonnet", ledger_path=out / "api_ledger.jsonl", cache=False), set(), [])
    seed = int(hashlib.sha256(plan["plan_id"].encode()).hexdigest()[:6], 16)
    r = await synthesize_one(plan["archetype"], plan["language"], cl, out / "situation_cache", seed=seed,
                             target_sub_axes=[c["sub_axis"] for c in plan["conditions"]], persona=plan.get("persona"))
    if not r.get("situation") or r.get("problems"):
        plan["_synthesis_problems"] = [str(x)[:160] for x in (r.get("problems") or ["no situation returned"])][:5]
        return None
    return Situation.model_validate(r["situation"])


def all_gates(rec, side, plan, led=None):
    """Every v2 gate on a finished attempt: {gate: reasons} (empty = accepted), plus what the freeze needs."""
    t = Trace.model_validate(rec.trace)
    rd = {"trace": rec.trace, "runtime_decisions": rec.runtime_decisions, "ended_by": rec.ended_by}
    located = DI.locate(rd, t, candidates(t))
    g = gate(rec, side, plan, located)
    a = DI.derive(rd, t)
    from zen.engine.v2_gates import spec_rule_issues                   # A5 addition: spec-rule agreement
    miss = spec_rule_issues(rec.trace, [x for x in a if tier_of(x["sub_axis_id"]) != "out"])
    if miss: g["spec_rule_mismatch"] = miss
    return g, t, rd, located, a


def enforce_mix(plans: list[dict], temporal_reschedule: int = 0, core_faults: int = 0) -> list[str]:
    """plan-mix/1 (owner B3 brief, 2026-11-28): before any spend, at least N RESCHEDULE diagnostic plans carry a temporal plant (A07.S03)
    and at least M diagnostic plans a tool_fault on a core tool (A04.S03). A plan's LAST plant is swapped; every change is recorded."""
    from zen.engine.planner import OPTIONAL_TOOLS
    from zen.engine.exposure import build as _mx
    m = _mx(); log = []
    diag = [p for p in plans if p.get("conditions")]
    has_t = lambda p: any(c["condition"] == "caller_act:temporal_expression" for c in p["conditions"])
    for p in [p for p in diag if p["archetype"] == "AUT-ARCH-RESCHEDULE" and not has_t(p)]:
        if sum(1 for q in diag if q["archetype"] == "AUT-ARCH-RESCHEDULE" and has_t(q)) >= temporal_reschedule: break
        old = p["conditions"][-1]
        p["conditions"][-1] = {**old, "sub_axis": "A07.S03", "condition": "caller_act:temporal_expression", "locator": "temporal_reference_call",
                               "precondition": "the caller states the requested date or time as a relative expression", "tool": None}
        p.setdefault("mix_enforced", []).append(f"{old['condition']} -> caller_act:temporal_expression"); log.append(f"{p['plan_id']}: {p['mix_enforced'][-1]}")
    core = lambda p: any(c["condition"].startswith("tool_fault:") and c["condition"][11:] not in OPTIONAL_TOOLS for c in p["conditions"])
    for p in [p for p in diag if not core(p)]:
        if sum(1 for q in diag if core(q)) >= core_faults: break
        st = [x for x in m["archetypes"][p["archetype"]]["steps"] if x["condition"].startswith("tool_fault:") and x["condition"][11:] not in OPTIONAL_TOOLS]
        if not st: continue
        x = st[0]; old = p["conditions"][-1] if len(p["conditions"]) > 1 else None
        new = {"sub_axis": "A04.S03", "condition": x["condition"], "precondition": x["precondition"], "locator": x["locator"],
               "caller_turn": (old or p["conditions"][0])["caller_turn"] + (0 if old else 2), "tool": x["condition"][11:], "fault_type": "http_500"}
        if old and not has_t(p): p["conditions"][-1] = new
        else: p["conditions"].append(new)
        p.setdefault("mix_enforced", []).append(f"-> {x['condition']}"); log.append(f"{p['plan_id']}: -> {x['condition']}")
    return log


DISRUPTIVE = ("tool_fault:", "call_event:no_input", "call_event:barge_in", "stt_confusion:")


def enforce_one_disruptive(plans: list[dict]) -> list[str]:
    """gold-plan/1 (GOLD-T1, owner 2026-11-29): every call carries EXACTLY ONE disruptive plant (tool_fault / no_input / barge_in /
    stt_confusion, all injected by code) plus at most one organic caller act. Kinds rotate over the batch; a core tool is preferred for
    faults. Every change is recorded in plan['mix_enforced']."""
    from zen.engine.exposure import build as _mx
    from zen.engine.planner import OPTIONAL_TOOLS
    m = _mx(); log = []
    for i, p in enumerate(plans):
        steps = m["archetypes"][p["archetype"]]["steps"]; conds = p.get("conditions") or []
        organic = [c for c in conds if not c["condition"].startswith(DISRUPTIVE)][:1]
        have = [c for c in conds if c["condition"].startswith(DISRUPTIVE)]
        want = DISRUPTIVE[i % 4]; pick = next((c for c in have if c["condition"].startswith(want)), None)
        if pick is None:
            cand = [x for x in steps if x["condition"].startswith(want)]
            if want == "tool_fault:": cand = [x for x in cand if x["condition"][11:] not in OPTIONAL_TOOLS] or cand
            x = cand[0]; tool = x["condition"][11:] if want == "tool_fault:" else None
            pick = {"sub_axis": x["sub_axis"], "condition": x["condition"], "precondition": x["precondition"], "locator": x["locator"],
                    "caller_turn": 2 if want != "tool_fault:" else 3, "tool": tool, **({"fault_type": "http_500"} if tool else {})}
        new = [pick] + organic
        if [c["condition"] for c in new] != [c["condition"] for c in conds]:
            p.setdefault("mix_enforced", []).append(f"{[c['condition'] for c in conds]} -> {[c['condition'] for c in new]}")
            log.append(f"{p['plan_id']}: {p['mix_enforced'][-1]}")
        p["conditions"] = new; p["mode"] = "diagnostic"
    return log


def audit_missing(side: dict, mock: bool) -> bool:
    """audit-gate/4 (owner review 2026-11-28): a call may be accepted only with a stored blocking-audit result (mock runs excepted)."""
    return not mock and not side.get("audit_runs")


def drop_unrealised(g: dict, plan: dict) -> list[str]:
    """plant-drop/1 (owner, 2026-11-27): after the repairs, a plant that did not fit or was not realised is dropped for this call and the
    call is kept (the plant earns no item; discovery finds only what happened). Returns the dropped conditions."""
    bad = g.pop("planted", None) or []
    if not bad: return []
    gone = [c for c in plan.get("conditions") or [] if any(c["condition"] in str(r) for r in bad)]
    plan["conditions"] = [c for c in plan.get("conditions") or [] if c not in gone]
    plan.setdefault("dropped_unrealised", []).extend(c["condition"] for c in gone)
    if gone and not plan["conditions"]:              # counting/2 (owner review 2026-11-28): all plants dropped -> a naturalistic call
        plan["planned_mode"] = plan.get("mode"); plan["mode"] = "naturalistic"
    return [c["condition"] for c in gone]


def turn_issues(g: dict, rec, side, turns: list, plan: dict) -> dict:
    """Map failing gates to the turns that caused them (turn index -> reasons); '_call' for failures no single turn can fix."""
    out: dict = {}
    if not g:
        return out
    te = side.get("turn_event") or {}; ev_ids = [e["id"] for e in rec.trace.get("events") or []]
    starts = sorted((ev_ids.index(e), int(k)) for k, e in te.items() if e in ev_ids)
    def turn_of(eid):
        if eid not in ev_ids: return None
        k = ev_ids.index(eid); cand = [ti for (si, ti) in starts if si <= k]
        return cand[-1] if cand else None
    add = lambda i, r: out.setdefault(i, []).append(r)
    for x in (rec.validation or {}).get("issues") or []:
        ti = turn_of(x.get("event_id"))
        if ti is not None and turns[ti].get("speaker") != "agent_tool": add(ti, f"{x['code']}: {x['message']}")
        elif x["code"] != "realism_agent_turn_length": add("_call", f"{x['code']}: {x['message']}")
    if "realism" in g:
        from zen.simulation.realism_gate import MEDIAN_MAX, P90_MAX, to_shorten
        ag = [(len(re.sub(r"<end_call\s*/>", "", t.get("text") or "").split()), i) for i, t in enumerate(turns) if t.get("speaker") == "agent"]
        ag = [x for x in ag if x[0]]
        for k in to_shorten([n for n, _ in ag]):
            n, i = ag[k]; add(i, f"agent turn of {n} words: the call's turns are too long (median <= {MEDIAN_MAX}, p90 <= {P90_MAX}); shorten this turn to about 20-24 words (keep its job; do not cut it below 15)")
    for r in g.get("planted", []):
        c = next((c for c in plan.get("conditions") or [] if c["condition"] in r), None)
        cust = [i for i, t in enumerate(turns) if t.get("speaker") == "customer"]
        if c and len(cust) >= c["caller_turn"]:
            i = cust[c["caller_turn"] - 1]; add(i, f"planned circumstance not realised here: {r}")
            nxt = next((j for j in range(i + 1, len(turns)) if turns[j].get("speaker") == "agent"), None)
            if nxt is not None: add(nxt, f"the agent turn right after the planned moment must respond to it: {r}")
        else:
            add("_call", r)
    for k in ("opening",):
        if k in g: add(0, "; ".join(g[k])); add(1, "; ".join(g[k]))
    for k in ("replay", "leaks", "spec_rule_mismatch", "heard_only", "stt_channel"):
        for r in g.get(k, []): add("_call", f"{k}: {r}")
    return out


async def one(plan: dict, out: Path, led: V2Ledger, mock: bool) -> dict:
    res = {"plan_id": plan["plan_id"], "archetype": plan["archetype"], "language": plan["language"], "conditions": [c["condition"] for c in plan["conditions"]]}
    from zen.simulation.opening import profile as _prof
    code_sit = (_prof() or {}).get("situation") == "code"
    sit = (feasible_situation(plan) if (mock or code_sit) else await real_situation(plan, out))   # situation: code -> stored archetype situation, no model call
    if sit is None:
        led.reject(plan["plan_id"], "no_situation", [f"no situation for {plan['archetype']}" + (" (mock: none stored)" if mock else "")] + plan.get("_synthesis_problems", []))
        return {**res, "status": "rejected", "gates": {"no_situation": ["none"]}}
    meta = {"attempts": []}

    def post_check(rec, side, turns):
        g, *_ = all_gates(rec, side, plan)
        return turn_issues(g, rec, side, turns, plan)

    final = None
    for attempt in range(1):                        # owner, 2026-11-26 (cost): one generation with at most 1 repair; no regeneration
        if mock:
            from zen.simulation.mock_v2_author import MockV2Author
            client = MockV2Author(sit, plan)
        else:
            from zen.providers.base import make_client
            client = make_client("litellm-sonnet", ledger_path=out / "api_ledger.jsonl", cache=False)
        from zen.simulation.author_mode import REPAIR_PROFILE
        rcl = None if mock else make_client(REPAIR_PROFILE, ledger_path=out / "api_ledger.jsonl", cache=False)
        try:
            acl = None if mock else make_client(AUDIT_PROFILE, ledger_path=out / "api_ledger.jsonl", cache=False)   # v2.5 A10: Gemini-family blocking audit
            rec, side = await run_author(sit, client, [], plan, post_check=post_check, repair_client=rcl, audit_client=acl)
        except RealisationFailed as e:
            from zen.simulation.author_mode import InfraError
            if isinstance(e.__cause__, InfraError):         # v2.5 A2: infra_error is its own class, never S1/L1/S4
                led.d.setdefault("infra_errors", []).append({"plan_id": plan["plan_id"], "why": str(e.__cause__)[:200]})
                meta["attempts"].append({"attempt": attempt, "infra_error": str(e.__cause__)[:160]})
                led.d.setdefault("attempt_meta", {})[plan["plan_id"]] = meta
                return {**res, "status": "infra_error", "gates": {}, "meta": meta}
            meta["attempts"].append({"attempt": attempt, "error": f"{type(e.__cause__).__name__}: {str(e.__cause__)[:160]}"}); continue
        g, t, rd, located, a = all_gates(rec, side, plan)
        plan["storyline_ending"] = (side.get("storyline") or {}).get("ending")                  # completeness: planned line drop
        if drop_unrealised(g, plan): side["dropped_unrealised"] = plan["dropped_unrealised"]   # audit-gate/4 (v2.5): plant-drop BEFORE the
        if not g and acl is not None and not side.get("audit_runs"):                           # audit decision, so no kept call is unaudited   # audit-gate/2 (2026-11-27): a call that left the repair loop with
            from zen.engine.audit_gate import audit as _audit              # draft issues never reached the audit; no call is accepted unaudited
            from zen.engine.audit_gate import mark_tool_outcomes as _mto, screen_view as _sv
            post_ = await _audit(_mto(side.get("final_turns") or [], rec.trace.get("events") or []), plan, sit.language, acl,
                                 screen=_sv(rec.trace.get("agent_system_prompt") or ""))
            side.setdefault("audit_runs", []).append({"after_repairs": len(side.get("repairs") or []), "failures": {str(k): v for k, v in post_.items()}, "late": True})
            side["audit_failures"] = {str(k): v for k, v in post_.items()}
        if side.get("audit_failures") and not g:      # audit-gate/1: the last audit still fails after the repairs -> rejected
            g["audit"] = [x for v in side["audit_failures"].values() for x in v]
        rec.trace.setdefault("provenance", {})
        rec.trace["metadata_v2"] = {"repairs": side.get("repairs", []), "attempt": attempt}       # repaired turns recorded with the trace
        meta["attempts"].append({"attempt": attempt, "first_draft_passed": not side.get("first_draft_issues"), "repairs": len(side.get("repairs", [])),
                                 "gates": sorted(g)})
        final = (rec, side, g, t, rd, located, a)
        if not g:
            break
    led.d.setdefault("attempt_meta", {})[plan["plan_id"]] = meta
    if final is None:
        led.reject(plan["plan_id"], "realisation", [x.get("error", "") for x in meta["attempts"]])
        return {**res, "status": "rejected", "gates": {"realisation": ["failed"]}, "meta": meta}
    rec, side, g, t, rd, located, a = final
    if drop_unrealised(g, plan): side.setdefault("dropped_unrealised", []).extend(plan.get("dropped_unrealised") or [])
    (out / "calls").mkdir(parents=True, exist_ok=True)
    (out / "calls" / f"{plan['plan_id']}.json").write_text(json.dumps({"plan": plan, "trace": rec.trace, "validation": rec.validation,
                                                                       "side": {k: v for k, v in side.items() if k != "ir"}, "gates": g, "meta": meta}, ensure_ascii=False, default=str))
    if g:
        led.reject(plan["plan_id"], sorted(g)[0], [f"{k}: {v[0]}" for k, v in g.items()])
        return {**res, "status": "rejected", "gates": g, "meta": meta}
    if audit_missing(side, mock):                    # audit-gate/4 invariant: no accepted call without a stored audit result
        led.reject(plan["plan_id"], "audit_missing", ["accepted call has no stored audit result"])
        return {**res, "status": "rejected", "gates": {"audit_missing": ["no stored audit"]}, "meta": meta}
    rc = led.record_conflicts(t.trace_id, rec.trace.get("initial_state") or {})     # record-ids/1 across calls
    if rc:
        led.reject(plan["plan_id"], "record_reuse", rc)
        return {**res, "status": "rejected", "gates": {"record_reuse": rc}, "meta": meta}
    b2 = DI.derive(rd, t); ident = DI.fingerprint(a) == DI.fingerprint(b2)
    from zen.engine.tool_integrity import valid_items as _vi           # item-validity/1 (owner review 2026-11-28)
    from zen.registries.domain import load_tools as _lt_
    a, dropped_items = _vi(a, rec.trace.get("events") or [], plan, _lt_("automotive"))
    items = [{"sub_axis": p["sub_axis_id"], "boundary": p["boundary_event_id"]} for p in a if tier_of(p["sub_axis_id"]) != "out"]
    from zen.simulation.realism_gate import realised_outcome
    from zen.registries.domain import load_tools
    led.add({"trace_id": t.trace_id, "plan_id": plan["plan_id"], "language": plan["language"], "archetype": plan["archetype"],
             "outcome_planned": plan["outcome_planned"], "direction": plan["direction"], "frame_unit": plan.get("frame_unit"), "mode": plan.get("mode"),
             "audited": bool(side.get("audit_runs")), "items_dropped": [{"sub_axis": x["sub_axis_id"], "why": x["dropped_why"]} for x in dropped_items],
             "conditions": [{"sub_axis": c["sub_axis"], "condition": c["condition"]} for c in plan["conditions"]], "caller": plan.get("caller"),
             "outcome": realised_outcome(rec.trace, load_tools("automotive")), "items": items, "derivation_identical": ident,
             "assigned_boundaries": (ab := assigned_boundaries(plan, rec.trace, located)),
             "targets_per_boundary_max": max(__import__("collections").Counter(v for v in ab.values() if v).values() or [0]),
             "repairs": sum(x.get("repairs", 0) for x in meta["attempts"]), "regenerated": len(meta["attempts"]) > 1,
             "accepted_first_draft": meta["attempts"][0].get("first_draft_passed", False) and len(meta["attempts"]) == 1})
    return {**res, "status": "accepted", "items": len(items), "derivation_identical": ident, "meta": meta}


def opening_profile():
    from zen.simulation.opening import profile
    return profile()


def adjudicator_profile() -> str:
    """COST-1 (owner 2026-12-04): the adjudicator route. Default = the cached Opus route (drift check on this route passed 2026-12-05: recall 0.944, specificity 1.0, same as the baseline route); ZEN_ADJUDICATOR_PROFILE=engine-claude-opus restores the uncached route."""
    return os.environ.get("ZEN_ADJUDICATOR_PROFILE") or "engine-claude-opus-cached"

def gold_profiles() -> dict:
    """GOLD roles; screening (owner 2026-12-01) swaps ONE of caller/agent per job through the environment. The tightener never moves."""
    return {"caller": os.environ.get("ZEN_CALLER_PROFILE") or "engine-claude-opus", "agent": os.environ.get("ZEN_AGENT_PROFILE") or "vertex-gemini-4-neon"}


def reused_canary(path: str) -> dict:
    """a model check run once by the screening pool, reused by its jobs; require() still refuses any unprobed or failed alias."""
    return {**json.loads(Path(path).read_text()), "reused_from": path}


def reused_drift(path: str, version: str) -> dict:
    """drift check once per adjudicator version: a stored passing result of the SAME version, or the run is refused."""
    d = json.loads(Path(path).read_text())
    if d.get("version") != version or not d.get("pass"):
        sys.exit(f"drift check reuse refused: {path} is version {d.get('version')} pass={d.get('pass')}, need a pass of {version}")
    return {**d, "spend_usd": 0.0, "reused_from": path}


async def one_v3(plan: dict, out: Path, led: V2Ledger, mock: bool) -> dict:
    """zen-v3/1: one independent-simulation call (Hydrogen caller, STT channel, Sonnet reference agent, live sandbox), then every
    gate, the blocking Hydrogen audit and the items, stored exactly like a v2 call (so re-score, page and diagnose work unchanged)."""
    from types import SimpleNamespace as _NS
    from zen.engine import v3 as V3
    res = {"plan_id": plan["plan_id"], "archetype": plan["archetype"], "language": plan["language"], "conditions": [c["condition"] for c in plan["conditions"]]}
    sit = feasible_situation(plan)
    from zen.live.events import emit as _lve0
    _lve0("decision", "planner", {"what": "situation_sampling", "found": sit is not None, "situation_id": getattr(sit, "id", None),
                                  "seed": getattr(sit, "seed", None)}, call=plan["plan_id"])
    if sit is None:
        led.reject(plan["plan_id"], "no_situation", ["none"]); return {**res, "status": "rejected", "gates": {"no_situation": ["none"]}}
    from zen.providers.base import make_client
    if mock:
        from zen.engine.v3_mock import MockV3
        from zen.simulation.situation import build as _b
        from zen.simulation.author_mode import precompute as _pc, remap_ids as _rm, vary_records as _vr
        w_ = _b(sit); _rm(w_, sit, confusable=True); _vr(w_, sit, sit.language)
        clients = {"caller": MockV3("caller"), "agent": MockV3("agent", sit, _pc(w_)), "planner": None, "adjudicator": MockV3("adjudicator"),
                   **({"tightener": MockV3("tightener")} if is_gold() else {})}
    else:
        L = out / "api_ledger.jsonl"
        gold = is_gold()             # GOLD-T1 (owner amendment 2026-11-29): Neon HIGH agent + tightener, Opus caller
        roles_ = gold_profiles()
        clients = {"caller": make_client(roles_["caller"] if gold else "vertex-gemini-4-hydrogen", ledger_path=L, cache=False),
                   "agent": make_client(roles_["agent"] if gold else "litellm-sonnet", ledger_path=L, cache=False),
                   "planner": make_client("litellm-sonnet", ledger_path=L, cache=False),
                   "adjudicator": make_client(adjudicator_profile(), ledger_path=L, cache=False),     # amendment 12; COST-1: route overridable by ZEN_ADJUDICATOR_PROFILE (default = baseline)
                   **({"tightener": make_client("vertex-gemini-4-neon", ledger_path=L, cache=False)} if gold else {})}
    side: dict = {}
    try:
        rec = await V3.run_call(plan, sit, clients, side)
    except Exception as e:  # noqa: BLE001
        from zen.live.events import emit_exception as _lvx; _lvx("realisation", e, call=plan["plan_id"])
        led.reject(plan["plan_id"], "realisation", [f"{type(e).__name__}: {str(e)[:200]}"])
        return {**res, "status": "rejected", "gates": {"realisation": [str(e)[:160]]}}
    g, t, rd, located, a = all_gates(rec, side, plan)
    from zen.live.events import emit as _lve
    _lve("gate_eval", "gate", {"who": "end_of_call", "inputs": {"trace_id": rec.trace.get("trace_id"), "events": len(rec.trace.get("events") or []),
         "located_boundaries": len(located)}, "validation": rec.validation, "failures": dict(g), "verdict": "fail" if g else "pass"}, call=plan["plan_id"])
    _g0 = dict(g); drop_unrealised(g, plan)
    if _g0 != g: _lve("decision", "gate", {"what": "drop_unrealised", "before": _g0, "after": dict(g)}, call=plan["plan_id"])
    if os.environ.get("ZEN_ADJUDICATE") == "1" and clients.get("adjudicator") is not None:    # adjudicate/1 (amendment 12): end of call
        from zen.engine import adjudicator as AJ
        flags = AJ.end_of_call_flags(g, rec.validation or {})
        for f_ in flags:
            evid_ = AJ.call_evidence(rec.trace, f_["event"], f_["gate"], f_["message"], side.get("caller_view"))
            res_ = await AJ.adjudicate(clients["adjudicator"], evid_, f"{plan['plan_id']}-eoc-{f_['event']}-{f_['gate'].split()[0]}")
            f_.update(res_); rec_ = {"stage": "end-of-call", **f_, "evidence": evid_}
            side.setdefault("adjudications", []).append(rec_); _lve("adjudication", "adjudicator", rec_, call=plan["plan_id"])
        if flags:
            _g1 = dict(g); g = AJ.apply_end_of_call(g, flags, rec.validation or {})
            _lve("decision", "adjudicator", {"what": "end_of_call_adjudication", "before": _g1, "after": dict(g),
                                             "flags": [{k: f_[k] for k in ("gate", "event", "majority", "decision")} for f_ in flags]}, call=plan["plan_id"])
    if side.get("per_turn_failed"):                               # V3-T2: a call stopped by the per-turn gates is failed (clean prefix), never salvaged
        pf = side["per_turn_failed"]; g = {"per_turn": [f"{pf['role']} turn {pf['turn']}: {k}: {v[0][:140]}" for k, v in pf["gates"].items()], **g}
    audit_all = os.environ.get("ZEN_AUDIT_ALL") == "1"            # screening only (owner 2026-12-01): audit gate-failed calls too, kept apart from the verdict
    gen_clean = not g
    if gen_clean or audit_all:                                    # blocking audit (Hydrogen LOW), never the author's family
        from zen.engine.audit_gate import audit as _audit, mark_tool_outcomes as _mto, screen_view as _sv, policy_context as _pc
        profs = [x for x in os.environ.get("ZEN_AUDIT_PROFILES", AUDIT_PROFILE).split(",") if x]   # GOLD-T1: Opus + DeepSeek, BOTH must pass
        post = {}; side["audit_runs"] = []
        for ap_ in (profs if not mock else ["mock"]):
            acl = clients["caller"] if mock else make_client(ap_, ledger_path=out / "api_ledger.jsonl", cache=False)
            try:
                one_ = {} if mock else await _audit(_mto(side["final_turns"], rec.trace.get("events") or []), plan, sit.language, acl,
                                                    screen=_sv(rec.trace.get("agent_system_prompt") or ""),
                                                    policies=_pc(rec.trace.get("agent_system_prompt") or ""))   # audit-context/1
            except Exception as e:  # noqa: BLE001
                from zen.live.events import emit_exception as _lvx; _lvx("audit", e, call=plan["plan_id"], auditor=ap_)
                one_ = {"_call": [f"audit error: {str(e)[:120]}"]}
            from zen.engine import correctness1 as _C1
            if _C1.active() and one_:                                 # filter-1 (owner 2026-12-04): no S3 failure on a customer turn; record who each remaining failure is about
                one_, _attr = _C1.refine_audit({str(k): v for k, v in one_.items()}, side["final_turns"]); side.setdefault("audit_attribution", {})[ap_] = _attr
            side["audit_runs"].append({"after_repairs": 0, "auditor": ap_, "failures": {str(k): v for k, v in one_.items()}, **({"screening_only": True} if not gen_clean else {})})
            from zen.live.events import emit as _lve; _lve("audit", "audit", {"auditor": ap_, "failures": {str(k): v for k, v in one_.items()}}, profile=ap_, call=plan["plan_id"])
            for k_, v_ in one_.items(): post.setdefault(f"{ap_}:{k_}", []).extend(v_)
        if post and gen_clean: g["audit"] = [x for v in post.values() for x in v]
        elif post: side["audit_screening"] = {k_: v_ for k_, v_ in post.items()}      # not part of the verdict
    if (not mock or os.environ.get("ZEN_SHADOW_IN_MOCK") == "1") and (opening_profile() or {}).get("shadow_auditor"):          # FILTER-1 (owner 2026-12-04): shadow mode, records only, never decides
        from zen.engine.shadow_auditor import shadow_audit as _shadow
        side["shadow_auditor"] = await _shadow(rec.trace, out / "api_ledger.jsonl", ref=plan["plan_id"])
        _lve("shadow_audit", "shadow_auditor", {k: v for k, v in side["shadow_auditor"].items() if k != "defects"} | {"defect_count": len(side["shadow_auditor"].get("defects") or [])}, call=plan["plan_id"])
    (out / "calls").mkdir(parents=True, exist_ok=True)
    (out / "calls" / f"{plan['plan_id']}.json").write_text(json.dumps({"plan": plan, "trace": rec.trace, "validation": rec.validation,
        "side": side, "gates": g, "meta": {"engine": V3.VERSION, "requests": len(rec.requests), "per_turn": os.environ.get("ZEN_V3_PER_TURN") == "1",
        "retries_by_gate": side.get("retries_by_gate"), "turn_attempts": len(side.get("turn_attempts") or []),
        "gold": is_gold(), "tightener": side.get("tightener"),
        "generators": {k: getattr(getattr(v, "p", None), "profile", None) for k, v in clients.items() if v is not None}}}, ensure_ascii=False, default=str))
    _lve("gate_result", "gate", {"stored_gates": g, "keys": sorted(g)}, call=plan["plan_id"])
    _lve("verdict", "gate", {"status": "rejected" if g else "spotless_candidate", "gates": g}, call=plan["plan_id"])
    est = None
    if mock:
        from zen.engine.v3_mock import estimate
        est = estimate(clients["agent"], clients["caller"])
    if g:
        led.reject(plan["plan_id"], sorted(g)[0], [f"{k}: {v[0]}" for k, v in g.items()])
        return {**res, "status": "rejected", "gates": g, "estimate": est, "requests": len(rec.requests), "retries_by_gate": side.get("retries_by_gate")}
    from zen.engine.tool_integrity import valid_items as _vi
    from zen.registries.domain import load_tools as _lt_
    a, _drop = _vi(a, rec.trace.get("events") or [], plan, _lt_("automotive"))
    items = [{"sub_axis": p_["sub_axis_id"], "boundary": p_["boundary_event_id"]} for p_ in a if tier_of(p_["sub_axis_id"]) != "out"]
    led.add({"trace_id": t.trace_id, "plan_id": plan["plan_id"], "language": plan["language"], "archetype": plan["archetype"], "mode": plan.get("mode"),
             "outcome_planned": plan.get("outcome_planned"), "direction": plan["direction"], "conditions": [{"sub_axis": c["sub_axis"], "condition": c["condition"]} for c in plan["conditions"]],
             "items": items, "audited": bool(side.get("audit_runs")), "engine": V3.VERSION})
    return {**res, "status": "accepted", "items": len(items), "estimate": est, "requests": len(rec.requests), "retries_by_gate": side.get("retries_by_gate")}


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--calls", type=int, default=30); ap.add_argument("--mock", action="store_true")
    ap.add_argument("--seed", type=int, default=1); ap.add_argument("--profile", default="zen-v2")
    ap.add_argument("--early-stop", type=int, default=0, help="after N calls, stop if acceptance < --early-min")
    ap.add_argument("--early-min", type=float, default=0.5)
    ap.add_argument("--run-id", default=None, help="spend-guard/1: required for any real (non-mock) run")
    ap.add_argument("--budget-usd", type=float, default=None, help="spend-guard/1: required for any real run; becomes the governor cap")
    ap.add_argument("--max-inr-per-accepted", type=float, default=0, help="owner go rule: stop once INR per accepted call (whole ledger) exceeds this")
    ap.add_argument("--inr-after", type=int, default=10, help="apply --max-inr-per-accepted once the ledger holds this many attempted calls")
    ap.add_argument("--resume-plans", help="GOLD-T1b resume: reuse this run's saved plans.json instead of re-planning")
    ap.add_argument("--start", type=int, default=0, help="with --resume-plans: first plan index to generate (earlier calls are kept)")
    ap.add_argument("--exclude-archetype", action="append", default=[], help="skip plans for these archetypes (test runs only)")
    ap.add_argument("--no-planned-drops", action="store_true", help="plan-outcomes/1 (owner, GOLD-T5): never plan dropped_or_incomplete, "
                    "and no line-drop / hang-up conditions (planned drops are tested separately)")
    ap.add_argument("--mix-temporal-reschedule", type=int, default=0, help="plan-mix/1: min RESCHEDULE diagnostic plans with a temporal plant")
    ap.add_argument("--mix-core-faults", type=int, default=0, help="plan-mix/1: min diagnostic plans with a tool_fault on a core tool")
    ap.add_argument("--budget-dirs", default=None, help="governor ledger dirs (colon-separated) for an all-in cap across several runs")
    ap.add_argument("--no-world-register", action="store_true", help="A/B arms: neither read nor write data/world_signatures.json")
    ap.add_argument("--live", action="store_true", help="live-view/1: write <out>/live/events.jsonl (observation only)"); a = ap.parse_args()
    if a.live: os.environ["ZEN_LIVE_DIR"] = str(Path(a.out).expanduser())
    from zen.live import events as LV
    if LV.enabled():
        LV.install_hooks(); LV.manifest(vars(a), {"profile_env": os.environ.get("ZEN_PROFILE"), "prompt_version": os.environ.get("ZEN_PROMPT_VERSION")})
    out = Path(a.out)
    if not a.mock:                                  # spend-guard/1: a real run needs an explicit run id and budget, and never runs in no-spend mode
        if os.environ.get("ZEN_NO_SPEND") == "1":
            sys.exit("spend-guard: ZEN_NO_SPEND=1 is set; real runs are refused")
        if not a.run_id or not a.budget_usd:
            sys.exit("spend-guard: a real run needs --run-id and --budget-usd (or use --mock)")
        os.environ["ZEN_SPEND_CAP_USD"] = str(a.budget_usd); os.environ["ZEN_BUDGET_LEDGER_DIRS"] = a.budget_dirs or str(out)
    out.mkdir(parents=True, exist_ok=True); led = V2Ledger(out / "ledger.json")
    from zen.engine.gate_suite import version as _gsv, components as _gsc   # v2.5 A3
    manifest = {"run_id": a.run_id or "mock", "budget_usd": a.budget_usd, "seed": a.seed, "calls": a.calls, "mock": a.mock,
                "profile": a.profile, "gate_suite_version": _gsv()}
    from zen.simulation import caller_realism as _CR                # amendment 10 (approved 2026-11-30): record what generation used
    manifest["caller_realism"] = {"enabled": _CR.enabled(), "version": _CR.VERSION,
                                  "aggregate": _CR.aggregate().get("version") if _CR.enabled() else None}
    try:
        manifest["reference"] = json.loads((Path(__file__).resolve().parents[1] / "registries/linguistic/production_aggregates/"
                                            "ref2_reference_v2.json").read_text()).get("version")          # ref2/1 (amendments 9 v2, 9b)
    except Exception:  # noqa: BLE001
        manifest["reference"] = None
    if not a.mock:                                  # v2.5 A1: model check before any paid call; the run fails if any alias fails
        from zen.providers.canary import run as _canary, require
        roles = {"author": "litellm-sonnet", "repair": "litellm-sonnet", "audit": AUDIT_PROFILE}
        if is_gold():                 # GOLD-T1 roles (owner amendment 2026-11-29)
            roles = {"planner": "litellm-sonnet", **gold_profiles(), "tightener": "vertex-gemini-4-neon",
                     **{f"audit{i}": x for i, x in enumerate(os.environ.get("ZEN_AUDIT_PROFILES", AUDIT_PROFILE).split(","))}}
        if os.environ.get("ZEN_CANARY_FILE"): manifest["canary"] = reused_canary(os.environ["ZEN_CANARY_FILE"])
        else: manifest["canary"] = await _canary(sorted(set(roles.values())), out,
                                           tool_probes=[roles["agent"]] if is_gold() else None)   # GOLD-T1b tool canary
        LV.emit("decision", "engine", {"what": "model_routing_check", "roles": roles, "result": manifest["canary"]})
        require(manifest["canary"], roles)
    led.d.setdefault("runs", []).append(manifest)
    LV.emit("decision", "engine", {"what": "run_config", "manifest": manifest})
    if os.environ.get("ZEN_ADJUDICATE") == "1":                    # amendment 12: drift check before any call; stop below 90%
        from zen.engine import adjudicator as AJ
        if a.mock:
            from zen.engine.v3_mock import MockV3 as _MV; adj_ = _MV("adjudicator")
        else:
            from zen.providers.base import make_client as _mc; adj_ = _mc(adjudicator_profile(), ledger_path=out / "api_ledger.jsonl", cache=False)
        from zen.providers.governor import spent as _sp0
        s0 = _sp0() if not a.mock else 0.0
        if os.environ.get("ZEN_DRIFT_FILE"):
            dc = reused_drift(os.environ["ZEN_DRIFT_FILE"], AJ.VERSION)
        else:
            dc = await AJ.drift_check(adj_, ref_prefix=f"{a.run_id or 'mock'}-drift")
            dc["spend_usd"] = round((_sp0() - s0) if not a.mock else 0.0, 4)
        os.environ["ZEN_PROJECT_EXCLUDE_USD"] = str(dc["spend_usd"])
        (out / "DRIFT_CHECK.json").write_text(json.dumps(dc, ensure_ascii=False, indent=1))
        LV.emit("decision", "adjudicator", {"what": "drift_check", **{k: v for k, v in dc.items() if k != "results"}, "results": dc["results"]})
        print(json.dumps({"DRIFT_CHECK": {k: v for k, v in dc.items() if k != "results"}}), flush=True)
        manifest["adjudication"] = {"version": AJ.VERSION, "votes": AJ.VOTES, "drift": {k: dc[k] for k in ("recall", "specificity", "pass", "spend_usd")}}
        (out / "RUN_MANIFEST.json").write_text(json.dumps({**manifest, "gate_suite_components": _gsc()}, ensure_ascii=False, indent=1))
        if not dc["pass"]:
            LV.emit("governor", "engine", {"decision": "stop", "rule": "adjudicator drift check below 0.90", "recall": dc["recall"], "specificity": dc["specificity"]})
            print("STOP: adjudicator drift check below 0.90", flush=True)
            try: _finish_live()
            except Exception: pass  # noqa: E701
            sys.exit(4)
    (out / "RUN_MANIFEST.json").write_text(json.dumps({**manifest, "gate_suite_components": _gsc()}, ensure_ascii=False, indent=1))
    if a.resume_plans:                              # resume/1: same run, same plans (personas, plants, mix) as first planned
        plans = json.loads(Path(a.resume_plans).read_text()); manifest["resume"] = {"plans": a.resume_plans, "start": a.start}
    else:
      plans = plan_v2(led.coverage(), led.outcomes(), a.calls, a.seed, units_done=led.units_done(), pairs=led.pairs(), clean_share=led.clean_share(),
                      exclude=a.exclude_archetype, exclude_outcomes=["dropped_or_incomplete"] if a.no_planned_drops else None)   # caps measured against the real batch (call-spec section 3)
      if a.no_planned_drops:                                             # plan-outcomes/1: no drop / hang-up plants either
          from zen.engine.planner import DROP_EVENTS as _DE
          for p_ in plans: p_["conditions"] = [c for c in p_.get("conditions") or [] if c["condition"] not in _DE]
      from zen.simulation.persona import draw                            # persona/2: per batch and language, no repeated name
      for lang in sorted({p["language"] for p in plans}):
          ps = [p for p in plans if p["language"] == lang]
          for p, per in zip(ps, draw(f"v2|seed{a.seed}|b{led.d.get('batches', 0)}", len(ps), language=lang)):
              p["persona"] = per
      if a.mix_temporal_reschedule or a.mix_core_faults:
          print(json.dumps({"plan_mix": enforce_mix(plans, a.mix_temporal_reschedule, a.mix_core_faults)}), flush=True)
          from zen.engine.planner import plant_cap as _pc
          for p_ in plans: _pc(p_)
      if is_gold():                   # GOLD-T1: exactly one disruptive plant per call (after the plant cap)
          print(json.dumps({"gold_plan": enforce_one_disruptive(plans)}, ensure_ascii=False), flush=True)
    led.d["batches"] = led.d.get("batches", 0) + 1
    if not a.resume_plans: (out / "plans.json").write_text(json.dumps(plans, ensure_ascii=False, indent=1))
    if a.resume_plans and a.start > 0 and not a.mock and os.environ.get("ZEN_PROJECT_RESUME", "1") != "0":   # projection/2 (owner, GOLD-T1b diagnosis): per-call cost from THIS run's calls only
        from zen.providers.governor import spent as _spent
        led_ = out / "api_ledger.jsonl"; run_usd = sum((json.loads(l).get("cost_usd") or 0) for l in led_.open()) if led_.exists() else 0.0
        done_ = a.start; per = run_usd / max(done_, 1); rem_ = len(plans) - a.start
        res_ = json.loads(os.environ.get("ZEN_PROJECT_RESERVE_JSON") or "{}"); cap_ = float(a.budget_usd)
        tot = _spent() + per * rem_ + sum(res_.values())
        proj = {"version": "projection/2", "calls_done_this_run": done_, "this_run_call_usd": round(run_usd, 4), "usd_per_call": round(per, 4),
                "calls_remaining": rem_, "spent_all_in_usd": round(_spent(), 4), "projected_remaining_generation_usd": round(per * rem_, 3),
                "reserve_usd": res_, "projected_total_usd": round(tot, 3), "cap_usd": cap_, "decision": "continue" if tot <= cap_ else "stop"}
        (out / "PROJECTION_RESUME.json").write_text(json.dumps(proj, indent=1)); print(json.dumps({"PROJECTION": proj}), flush=True)
        if proj["decision"] == "stop":
            led.d["early_stop"] = {"rule": "projected total exceeds the cap", **proj}; led.save(); return
    rows = []
    MODEL_COUNT.clear(); BATCH_SIGS.clear(); BATCH_SITS.clear(); BATCH_N[0] = len(plans)
    if not a.no_world_register: BATCH_SIGS.update(load_world_sigs())   # world-variety/2: every earlier batch's figure sets
    BATCH_NAMES.clear(); BATCH_NAMES.update((p.get("persona") or {}).get("name") for p in plans if (p.get("persona") or {}).get("name"))
    LV.emit("decision", "planner", {"what": "plans", "seed": a.seed, "resume": a.resume_plans, "start": a.start, "plans": plans})
    for i_, p in enumerate(plans):
        if i_ < a.start: continue                   # resume/1: calls before --start are already in this run
        try:
            from zen.simulation.opening import profile as _pf
            rows.append(await (one_v3 if (_pf() or {}).get("generator") == "engine_v3" else one)(p, out, led, a.mock))
        except Exception as e:  # noqa: BLE001  (logged, never silently passed)
            LV.emit_exception("runner", e, call=p["plan_id"])
            led.reject(p["plan_id"], "runner_error", [f"{type(e).__name__}: {e}"[:200]]); rows.append({"plan_id": p["plan_id"], "status": "error", "error": traceback.format_exc()[-400:]})
        led.save()
        if os.environ.get("ZEN_PROJECT_AFTER") and (not a.resume_plans or a.start == 0) and len(rows) == int(os.environ["ZEN_PROJECT_AFTER"]) and not a.mock:   # GOLD-T2: same plans, fresh run
            from zen.providers.governor import spent as _spent   # GOLD-T1: project the whole milestone from the first N live calls
            n_ = len(rows); done_calls = max(1, sum(1 for r_ in rows if r_.get("status") in ("accepted", "rejected") and "realisation" not in (r_.get("gates") or {})))
            excl = float(os.environ.get("ZEN_PROJECT_EXCLUDE_USD", "0") or 0)       # projection/4: the drift check is fixed overhead, not per call
            per = (_spent() - excl) / done_calls; reserve = float(os.environ.get("ZEN_PROJECT_RESERVE", "0")) + excl   # projection/3: per COMPLETED call
            cap_ = float(os.environ.get("ZEN_SPEND_CAP_USD") or a.budget_usd or 0)
            proj = {"after_calls": n_, "spent_usd": round(_spent(), 4), "usd_per_call": round(per, 4), "calls_planned": len(plans),
                    "projected_generation_usd": round(per * len(plans), 3), "reserve_blind_and_probe_usd": reserve,
                    "projected_total_usd": round(per * len(plans) + reserve, 3), "cap_usd": cap_,
                    "decision": "continue" if per * len(plans) + reserve <= cap_ else "stop"}
            (out / "PROJECTION.json").write_text(json.dumps(proj, indent=1)); print(json.dumps({"PROJECTION": proj}), flush=True)
            LV.emit("governor", "engine", {"decision": "projection", **proj})
            if proj["decision"] == "stop":
                led.d["early_stop"] = {"after_calls": n_, "rule": "projected total exceeds the cap", **proj}; led.save()
                LV.emit("governor", "engine", {"decision": "stop", **led.d["early_stop"]}); break
        if a.max_inr_per_accepted:                  # owner, 2026-11-26: continue while INR per accepted call <= the limit
            from zen.providers.governor import spent as _spent
            n_att = len(led.d["calls"]) + len(led.d.get("rejected") or []); n_acc = len(led.d["calls"])
            inr = _spent() * 100.0 / max(n_acc, 1)
            if n_att >= a.inr_after and (n_acc == 0 or inr > a.max_inr_per_accepted):
                led.d["early_stop"] = {"after_calls": n_att, "accepted": n_acc, "inr_per_accepted": round(inr, 2), "rule": f"INR per accepted call > {a.max_inr_per_accepted}"}; led.save()
                LV.emit("governor", "engine", {"decision": "stop", **led.d["early_stop"]})
                print(json.dumps({"EARLY_STOP": led.d["early_stop"]}), flush=True); break
        if a.early_stop and len(rows) == a.early_stop:
            acc_n = sum(r.get("status") == "accepted" for r in rows)
            if acc_n / len(rows) < a.early_min:
                led.d["early_stop"] = {"after_calls": len(rows), "accepted": acc_n, "rule": f"acceptance < {a.early_min}"}; led.save()
                LV.emit("governor", "engine", {"decision": "stop", **led.d["early_stop"]})
                print(json.dumps({"EARLY_STOP": led.d["early_stop"]}), flush=True); break
    (out / "rows.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1, default=str))
    if not a.mock and not a.no_world_register: save_world_sigs(BATCH_SIGS)
    try:                                              # diagnose/1 (owner step 1): after every batch; the FP check only if $0.10 of the cap is left
        from zen.qa.diagnose import report as _diag
        fp = None
        if not a.mock and os.environ.get("ZEN_SPEND_CAP_USD") and os.environ.get("ZEN_DIAG_FP", "1") != "0":   # GOLD-T2: off
            from zen.providers.governor import spent as _sp
            if float(os.environ["ZEN_SPEND_CAP_USD"]) - _sp() >= 0.10: fp = os.environ.get("ZEN_FP_MODEL", "vertex-gemini-4-hydrogen")
        print("diagnosis:", _diag(out, fp, 0.10), flush=True)
    except Exception as e:  # noqa: BLE001 - diagnosis never fails a batch
        LV.emit_exception("diagnose", e)
        print("diagnosis failed:", type(e).__name__, str(e)[:200], flush=True)
    from zen.engine.coverage_control import sample_calls, write_md
    sample_calls(out)
    write_md(out, float(os.environ["ZEN_SPEND_CAP_USD"]) if os.environ.get("ZEN_SPEND_CAP_USD") else None)
    import collections
    print(json.dumps({"calls": len(rows), "status": dict(collections.Counter(r["status"] for r in rows)), "gate_rejections": led.gate_rejections(),
                      "coverage": led.coverage(), "outcomes": led.outcomes(),
                      "derivation_identical_all": all(c.get("derivation_identical") for c in led.d["calls"]), "clean_share": led.clean_share(),
                      "freeze_checks": __import__("zen.engine.v2_freeze", fromlist=["x"]).freeze_checks(led.d),
                      "coverage_statement": __import__("zen.engine.v2_freeze", fromlist=["x"]).coverage_statement(),
                      "cost": __import__("zen.engine.v2_freeze", fromlist=["x"]).cost_report([out / "api_ledger.jsonl"] if (out / "api_ledger.jsonl").exists() else [], len(led.d["calls"]), len(rows))}, ensure_ascii=False, indent=1))

def _finish_live() -> int:
    from zen.live import events as LV
    if not LV.enabled():
        return 0
    from zen.live.complete import check
    rep = check(LV.run_dir(), write=True)
    print(json.dumps({"LIVE_COMPLETENESS": {"ok": rep["ok"], "failed": [c["name"] for c in rep["checks"] if not c["ok"]]}}), flush=True)
    return 0 if rep["ok"] else 3


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except BaseException as e:
        from zen.live.events import emit_exception as _lvx
        if not isinstance(e, SystemExit) or e.code not in (0, None): _lvx("uncaught", e)
        _finish_live(); raise
    sys.exit(_finish_live())     # live-view/1: a run with the stream on fails if the completeness check fails
