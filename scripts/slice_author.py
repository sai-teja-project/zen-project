"""M-META vertical slice authoring (owner 2026-12-01): ONE deployment, the dealer service line. Cap $6 for authoring and sourcing.

Authors: Opus for domain (builder's choice, flagged), use case, deployment, prompts; Sonnet for tools, scenarios, situation templates,
transitions and hi/ta locale phrasing. Review (A5): Gemini AND the non-authoring Anthropic model must accept. A rejected item gets ONE
revision round with the reviewers' reasons (distinct ids, every attempt kept). Any alarm stops the run and is reported; a rerun with the
same --out resumes. Nothing is approved here: the output is the owner's approval batch (flagged items first) plus a ₹0 dry compile.

Usage: slice_author.py --out ~/zen_experiments/m-meta-slice [--cap-usd 6] [--mock] [--only-assemble]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.meta import authoring as A  # noqa: E402
from zen.meta import validators as V  # noqa: E402
from zen.meta.script_convention import convention_text  # noqa: E402

OPUS, SONNET, GEMINI = "engine-claude-opus", "litellm-sonnet", "litellm-gemini-3.7-flash"
AUTHOR = {"domain": OPUS, "use_cases": OPUS, "tools": SONNET, "scenarios": SONNET, "situation_templates": SONNET,
          "unobserved_transitions": SONNET, "deployments": OPUS, "prompts": OPUS, "locale_phrasing": SONNET}
ORDER = list(AUTHOR)
LAYER_CAPS = {"tools": 0.40}            # owner 2026-12-01: re-authoring the tools costs at most $0.40 (within the $6 slice cap)
DEPLOYMENT, USE_CASE = "DEP-SERVICE", "UC-SVC"
LOCALES = ("hi-IN", "ta-IN")
# (slice scenario id, catalog scenario, name, direction)
SCENARIOS = [("SC-SVC-1", "AUT-04-S2", "Reschedule or cancel a service appointment", "inbound"),
             ("SC-SVC-2", "AUT-04-S10", "Additional repair estimate approval", "outbound"),
             ("SC-SVC-3", "AUT-04-S8", "Repair status enquiry, with a callback when the status is not final", "inbound"),
             ("SC-SVC-4", "AUT-04-S12", "Vehicle ready and final bill notification", "outbound")]
CHAIN = ("SC-SVC-3", "SC-SVC-1")             # within-deployment chain, both inbound (mixed-direction chains do not compile)
TOOLS = ["get_appointment", "get_service_slots", "reschedule_appointment", "get_job_card", "approve_estimate_items", "get_bill",
         "schedule_callback", "transfer_to_human"]


def _j(x) -> str:
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def _clean(item: dict) -> dict:
    return {k: v for k, v in item.items() if k not in ("prov", "_prov")}


def repo_tools() -> dict[str, dict]:
    return {t["name"]: t for t in yaml.safe_load((REPO / "registries/domains/automotive/tools.yaml").read_text())["tools"]}


SUPPORTED = "id, ref, date, price, amount, int, bool, slots, registration, model, or enum:a|b"
APPROVE = "approve_estimate_items"
CONTRACT = {APPROVE: "It records the customer's decision for EACH additional-estimate item, approvals AND declines, so a decline is logged on the job card: "
                     "params include item_id (ref from get_job_card) and a `decision` enum param with values approved|declined (called once per item); "
                     "returns include a `decision` field of type enum:approved|declined."}


def figure_names(out: Path) -> list[str]:
    dom = items_of(out, "domain")
    return sorted((dom[0].get("figure_ranges") or {}) if dom else [])


def tool_contract_problems(tools: list[dict]) -> list[str]:
    """owner 2026-12-01: approve_estimate_items records approvals AND declines (a decision field per item)."""
    t = next((x for x in tools if x.get("name") == APPROVE), None)
    if t is None: return []
    dec = next((p for p in t.get("params") or [] if p.get("name") == "decision" and p.get("type") == "enum"), None)
    vals = " ".join(dec.get("enum") or []).lower() if dec else ""
    out = []
    if not (dec and "approv" in vals and "declin" in vals): out.append(f"{APPROVE}: needs a `decision` enum param with approved and declined values (declines are logged too)")
    if not any(k == "decision" and str(v).startswith("enum:") and "declin" in v for k, v in (t.get("returns") or {}).items()):
        out.append(f"{APPROVE}: needs a `decision` enum return including declined")
    return out


def key_of(layer: str, item: dict, i: int) -> str:
    return {"tools": item.get("name"), "locale_phrasing": item.get("locale"), "prompts": item.get("kind")}.get(layer) or item.get("id") or f"{layer}-{i}"


def registry(out: Path, layer: str) -> list[dict]:
    f = out / layer / "registry.jsonl"
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []


def latest(out: Path, layer: str) -> dict[str, dict]:
    """item id without the revision suffix -> its latest registry row (item, status via prov)."""
    got: dict[str, dict] = {}
    for r in registry(out, layer): got[r["registry_item"].replace("-V2", "")] = r
    return got


def status_of(item: dict) -> str:
    return (item.get("prov") or item.get("_prov") or {}).get("status") or "?"


def items_of(out: Path, layer: str) -> list[dict]:
    return [r["item"] for _, r in sorted(latest(out, layer).items())]


def plan(layer: str, out: Path) -> list[tuple[str, dict]]:
    """[(ref text, expectation)] for a layer, built from the items already authored."""
    rt = repo_tools(); uc = [_clean(x) for x in items_of(out, "use_cases")]; tools = [_clean(x) for x in items_of(out, "tools")]
    names = [t["name"] for t in tools] or TOOLS
    sc = [_clean(x) for x in items_of(out, "scenarios")]
    compact = [{k: t.get(k) for k in ("name", "params", "returns", "errors")} for t in tools]
    if layer == "domain":
        return [(f"the dealer service line only. Record kinds the sandbox holds: customer, vehicle, appointment, service_slot, job_card, estimate, bill, callback. Passenger cars only, fictional brands. figure_ranges for the amount fields: estimate_amount, additional_amount, bill_total. Tools that will use it: {', '.join(TOOLS)}", {})]
    if layer == "use_cases":
        return [(f"id {USE_CASE}; business dealer; direction both; the dealer service line covering: " + "; ".join(f"{c} {n} ({d})" for _, c, n, d in SCENARIOS)
                 + f". Tools available: {', '.join(TOOLS)}. Policies must include identity before disclosure, consent before any booking change or approval, and escalation.",
                 {"fields": {"id": USE_CASE}})]
    if layer == "tools":
        amounts = ", ".join(figure_names(out)) or "(none authored yet)"
        return [(f"the capability of the existing tool {n}; use exactly this name. Existing definition (the old description of its capability only; ignore its field types): {_j({k: rt[n].get(k) for k in ('name', 'description', 'params')})}. "
                 f"Other tools in this set (do not overlap): {', '.join(x for x in TOOLS if x != n)}. Return field types must each be {SUPPORTED}; an amount is typed 'amount' and its field is named exactly one of: {amounts}. "
                 + CONTRACT.get(n, ""), {"fields": {"name": n}}) for n in TOOLS]
    if layer == "scenarios":
        return [(f"scenario {c} '{n}', direction {d}. Use id {sid}, use_case_id {USE_CASE}, situation_template ST-{sid[3:]}. Use case: {_j(uc[0] if uc else {})}. Tools (use only these names): {_j(compact)}. Keep it to one or two paths.",
                 {"fields": {"id": sid, "use_case_id": USE_CASE, "direction": d, "situation_template": f"ST-{sid[3:]}"}, "allowed_tools": names}) for sid, c, n, d in SCENARIOS]
    if layer == "situation_templates":
        byid = {s["id"]: s for s in sc}
        return [(f"{sid}: {_j(byid.get(sid, {}))}. Use id ST-{sid[3:]}, scenario_id {sid}; outcome_reasons has every outcome id of the scenario.",
                 {"fields": {"id": f"ST-{sid[3:]}", "scenario_id": sid}}) for sid, _, _, _ in SCENARIOS]
    if layer == "unobserved_transitions":
        a, b = (next((s for s in sc if s["id"] == x), {"id": x}) for x in CHAIN)
        return [(f"from {a['id']} '{a.get('name')}' (inbound) to {b['id']} '{b.get('name')}': the caller, already on the line, goes on to the second matter. Use id TR-SVC-1, direction inbound, evidence plausible_unobserved.",
                 {"fields": {"id": "TR-SVC-1", "from_scenario": CHAIN[0], "to_scenario": CHAIN[1], "evidence": "plausible_unobserved"}})]
    if layer == "deployments":
        return [(f"id {DEPLOYMENT}, the dealer service line; use_cases [{USE_CASE}]; directions inbound and outbound; tools: {', '.join(names)}. Use case: {_j(uc[0] if uc else {})}. Include agent_register for {', '.join(LOCALES)}.",
                 {"fields": {"id": DEPLOYMENT, "use_cases": [USE_CASE]}, "allowed_tools": names})]
    if layer == "prompts":
        dep = [_clean(x) for x in items_of(out, "deployments")]
        base = (f"deployment {_j(dep[0] if dep else {})}. Use case SOP and policies: {_j({k: (uc[0] if uc else {}).get(k) for k in ('sop', 'persona', 'policies')})}. "
                f"deployment_id {DEPLOYMENT}, version 1.")
        have = latest(out, "prompts").get("prompts-001")
        prod = _clean(have["item"]) if have else None
        pair = f" Copy business_facts and policies EXACTLY from the production_prompt: {_j({k: prod.get(k) for k in ('business_facts', 'policies')})}." if prod else ""
        must = [convention_text(l) for l in LOCALES]
        return [(f"production_prompt for {base}", {"fields": {"kind": "production_prompt", "deployment_id": DEPLOYMENT}, "text_contains": must}),
                (f"zen_prompt for {base}{pair}", {"fields": {"kind": "zen_prompt", "deployment_id": DEPLOYMENT}, "text_contains": must})]
    return [(f"{loc} (dealer service line, use case {USE_CASE}; passenger cars)", {"fields": {"locale": loc}}) for loc in LOCALES]


def spent(out: Path) -> float:
    return sum(float(json.loads(l).get("cost_usd") or 0) for f in out.rglob("api_ledger.jsonl") for l in f.read_text().splitlines() if l.strip())


def sourcing_spent(out: Path) -> float:
    f = out / "sourcing_spend.json"
    return float(json.loads(f.read_text()).get("usd", 0)) if f.exists() else 0.0


def total_items() -> int:
    return 1 + 1 + len(TOOLS) + len(SCENARIOS) * 2 + 1 + 1 + 2 + len(LOCALES)


def gazetteer(out: Path):
    from zen.meta.schemas import Domain
    from zen.meta import locale as L
    dom = items_of(out, "domain")
    try: d = Domain.model_validate(dom[0]) if dom else None
    except ValueError: d = None
    return V.gazetteer(d, [L.build_pack(l) for l in LOCALES])


def sunk(out: Path) -> float:
    """money already spent on discarded attempts (folders named *_attempt*): counted in the total, never in the per-item average."""
    return sum(float(json.loads(l).get("cost_usd") or 0) for f in out.glob("*_attempt*/**/api_ledger.jsonl") for l in f.read_text().splitlines() if l.strip())


def project(out: Path, spent_total: float, done: int) -> float:
    """spent so far + (cost per item of the CURRENT attempts) x items still to author. Before this, sunk attempts inflated the average
    (2026-12-01: a $0.03 tool item projected $11 against the $6 cap)."""
    live = max(0.0, spent_total - sunk(out))
    return spent_total + (live / done * max(0, total_items() - done) if done else 0)


def S_layer_spend(out: Path, layer: str) -> float:
    f = out / layer / "api_ledger.jsonl"
    return sum(float(json.loads(l).get("cost_usd") or 0) for l in f.read_text().splitlines() if l.strip()) if f.exists() else 0.0


def layer_ctx(out: Path, layer: str) -> dict:
    """what code needs to check a layer's items: literals, amount names, and the tools a scenario's figures come from."""
    if layer == "situation_templates": return {"gazetteer": gazetteer(out)}
    if layer == "tools": return {"figure_names": figure_names(out)}
    if layer == "scenarios":
        from zen.meta.schemas import ToolSpec
        try: return {"tools": [ToolSpec.model_validate(x) for x in items_of(out, "tools")]}
        except ValueError: return {}
    return {}


def run_one(out: Path, layer: str, idxs: list[int], specs: list[tuple[str, dict]], cap: float, mock: bool, reasons: dict[int, str] | None, records: list) -> list[dict]:
    """one A.Run per item (its own ref and expectation), sharing the layer's records so the alarm rates cover the whole layer."""
    out_rows = []
    author = "mock-meta-author" if mock else AUTHOR[layer]
    first = "mock-meta-reviewer" if mock else GEMINI
    second = "mock-meta-reviewer" if mock else (SONNET if author == OPUS else OPUS)

    def projector():
        sp = spent(out) + sourcing_spent(out)
        done = sum(len(latest(out, l)) for l in ORDER)
        return sp, project(out, sp, done), cap
    for i in idxs:
        ref, exp = specs[i]
        if reasons and i in reasons:
            ref += f" The previous version of this item was rejected by reviewers for: {reasons[i]} Write a corrected version."
        sp = spent(out) + sourcing_spent(out)
        if sp >= cap: raise A.AlarmStop({"kind": "projection_over_cap", "detail": f"spent ${sp:.3f} >= cap ${cap}"})
        lc = LAYER_CAPS.get(layer)
        if lc is not None and S_layer_spend(out, layer) >= lc: raise A.AlarmStop({"kind": "layer_cap", "detail": f"{layer} spent ${S_layer_spend(out, layer):.3f} >= its cap ${lc}"})
        run = A.Run(layer=layer, author=author, reviewer=first, run_dir=out / layer, cap_usd=cap, n_items=1, refs=[ref], second_reviewer=second,
                    expect=[] if mock else [exp], ctx=layer_ctx(out, layer),
                    projector=projector, records=records, id_suffix="-V2" if reasons else "", item_offset=i)
        res = A.run_sync(run); out_rows += res
    return out_rows


def author_all(out: Path, cap: float, mock: bool) -> dict:
    status: dict = {}
    for layer in ORDER:
        specs = plan(layer, out); records: list = []
        try:
            for i in range(len(specs)):
                key = f"{layer}-{i+1:03d}"
                if key not in latest(out, layer):
                    if layer == "prompts": specs = plan(layer, out)          # the zen_prompt copies the production prompt's facts
                    run_one(out, layer, [i], specs, cap, mock, None, records)
                row = latest(out, layer).get(key)
                if row and status_of(row["item"]) == "rejected" and not row["registry_item"].endswith("-V2"):
                    why = " ".join(x for r in (out / layer / "authoring.jsonl").read_text().splitlines() for rec in [json.loads(r)]
                                   if rec.get("item_id") == key and rec.get("verdict") == "reject" for x in rec.get("reasons", [])[:3])[:1500]
                    run_one(out, layer, [i], specs, cap, mock, {i: why}, records)
            status[layer] = "done"
        except A.AlarmStop as e:
            status[layer] = {"alarm": e.alarm}; status["stopped"] = e.alarm
        except Exception as e:  # noqa: BLE001  transport errors are recorded, not hidden
            status[layer] = {"error": f"{type(e).__name__}: {e}"[:400]}; status["stopped"] = status[layer]
        (out / "slice_status.json").write_text(json.dumps(status, indent=1, default=str))
        print(f"{layer:24s} {'STOPPED' if 'stopped' in status else 'done':8s} spent ${spent(out):.3f} of ${cap}", flush=True)
        if "stopped" in status: break
    return status


# ---- assembly: code-assigned fields, cross-item checks, dry compile (no model call, no approval) ------------------------------------
def code_fields(out: Path) -> dict:
    """fields code assigns, never the model: the deployment's STT profile and the prompt hashes."""
    from zen.simulation import stt_profile as SP
    return {"caller_stt_profile": {l: SP.assign(l)[DEPLOYMENT] for l in LOCALES},
            "prompt_sha256": {f"{x['deployment_id']}/{x['kind']}": hashlib.sha256(x["text"].encode()).hexdigest()
                              for x in (r["item"] for r in registry(out, "prompts"))}}


def _prompts(out: Path) -> list[dict]:
    """latest version of each (deployment, kind): one deployment in the slice, but never mix two deployments' prompts."""
    got = {}
    for r in registry(out, "prompts"): got[(r["item"]["deployment_id"], r["item"]["kind"])] = r["item"]
    return list(got.values())


def cross_checks(out: Path) -> list[str]:
    from zen.meta.schemas import Deployment, PromptVersion, Scenario, ToolSpec, UseCase
    problems: list[str] = []

    def typed(layer, cls):
        got = []
        for x in items_of(out, layer):
            try: got.append(cls.model_validate(x))
            except ValueError as e: problems.append(f"{layer}/{x.get('id') or x.get('name') or x.get('kind')}: {str(e)[:300]}")
        return got
    tools, sc, dp, pr, uc = typed("tools", ToolSpec), typed("scenarios", Scenario), typed("deployments", Deployment), typed("prompts", PromptVersion), typed("use_cases", UseCase)
    problems += V.tool_overlaps(tools)
    problems += tool_contract_problems(items_of(out, "tools"))
    names = [] if "default" in figure_names(out) else figure_names(out)             # a "default" range accepts any amount name
    problems += [f"{t.name}.{f}: amount field must be named one of {names}" for t in tools for f, k in t.returns.items() if k == "amount" and names and f not in names]
    if sc and tools: problems += V.scenario_tool_matrix(sc, tools)[1] + [x for s in sc for x in V.figure_problems(s, tools)]
    by = {p.kind: p for p in pr}
    if len(by) == 2: problems += list(V.prompt_pair_problems(by["production_prompt"], by["zen_prompt"]))
    canonical = [ToolSpec.model_construct(name=n) for n in repo_tools()]
    if dp and uc: problems += V.deployment_problems(dp, canonical, uc)
    for layer, want in (("scenarios", [s[0] for s in SCENARIOS]), ("tools", TOOLS), ("locale_phrasing", list(LOCALES))):
        have = {x.get("id") or x.get("name") or x.get("locale") for x in items_of(out, layer)}
        problems += [f"{layer}: {w} is missing" for w in want if w not in have]
    return problems


def dry_compile(out: Path) -> dict:
    """8 CallInfos (4 hi/ta pairs, both directions, one chain) compiled in memory to find problems BEFORE approval. Test-only approval of
    edges so the walker can run; nothing is stored as approved."""
    import datetime as dt
    import random
    from zen.meta import locale as L
    from zen.meta.compiler import Catalog, CoverageLedger, compile_call
    from zen.meta.schemas import Approval, Deployment, Domain, PromptVersion, Scenario, SituationTemplate, ToolSpec, TransitionEdge, UseCase
    ok = {"status": "approved", "approval": Approval(by="dry-compile-only", at="1970-01-01T00:00:00", batch="DRY").model_dump()}
    try:
        cf = code_fields(out)
        cat = Catalog(domain=Domain.model_validate(items_of(out, "domain")[0]), use_cases=[UseCase.model_validate(x) for x in items_of(out, "use_cases")],
                      scenarios=[Scenario.model_validate(x) for x in items_of(out, "scenarios")], tools=[ToolSpec.model_validate(x) for x in items_of(out, "tools")],
                      templates=[SituationTemplate.model_validate(x) for x in items_of(out, "situation_templates")],
                      edges=[TransitionEdge.model_validate({**x, "prov": ok}) for x in items_of(out, "unobserved_transitions")],
                      deployments=[Deployment.model_validate({**x, "caller_stt_profile": cf["caller_stt_profile"]}) for x in items_of(out, "deployments")],
                      # frozen only in memory: approval freezes them for real
                      prompts=[PromptVersion.model_validate({**x, "frozen": True, "sha256": cf["prompt_sha256"][f"{x['deployment_id']}/{x['kind']}"]}) for x in _prompts(out)])
        authored = {x["locale"]: x for x in items_of(out, "locale_phrasing")}
        packs = {l: L.merge_authored(L.build_pack(l), {**authored.get(l, {}), "_source": "slice"}) for l in LOCALES}
    except Exception as e:  # noqa: BLE001
        return {"ok": 0, "of": 8, "problems": [f"catalog does not load: {type(e).__name__}: {e}"[:600]]}
    ledger, taken, got, probs = CoverageLedger(), set(), 0, []
    for k, (start, direction) in enumerate([(s[0], s[3]) for s in SCENARIOS]):
        for loc in LOCALES:
            last = None
            for seed in range(30):
                try:
                    compile_call(cat, DEPLOYMENT, packs[loc], list(packs.values()), ledger, seed=1000 * k + seed, taken=taken, call_date=dt.date(2026, 12, 7),
                                 start=start, direction=direction, pair_id=f"P{k}"); got += 1; last = None; break
                except Exception as e:  # noqa: BLE001
                    last = f"{start}/{loc}: {type(e).__name__}: {e}"[:400]
            if last: probs.append(last)
    return {"ok": got, "of": 8, "problems": probs}


def batch(out: Path, cap: float) -> dict:
    """the owner's approval batch: flagged items first (rejected, needs_source, review_failed, reviewer disagreement), then accepted."""
    rows = []
    for layer in ORDER:
        recs = [json.loads(l) for l in (out / layer / "authoring.jsonl").read_text().splitlines()] if (out / layer / "authoring.jsonl").exists() else []
        for key, r in sorted(latest(out, layer).items()):
            item, rid = r["item"], r["registry_item"]
            verdicts = {x["role"]: x["verdict"] for x in recs if x.get("item_id") == rid and x.get("role", "").startswith("reviewer") and x.get("verdict")}
            st = status_of(item)
            flags = ([st] if st not in ("reviewed", "mock") else []) + (["reviewers disagree"] if len(set(verdicts.values())) > 1 else []) + \
                    (["revised once"] if rid.endswith("-V2") else []) + (["author choice by builder"] if layer == "domain" else [])
            rows.append({"layer": layer, "id": key_of(layer, item, 0), "status": st, "flags": flags, "verdicts": verdicts,
                         "reasons": [x for rec in recs if rec.get("item_id") == rid and rec.get("verdict") in ("reject", "needs_source") for x in rec.get("reasons", [])],
                         "item": _clean(item)})
    rows.sort(key=lambda r: (r["status"] in ("reviewed", "mock"), not r["flags"], ORDER.index(r["layer"])))
    res = {"deployment": DEPLOYMENT, "cap_usd": cap, "spent_usd": round(spent(out) + sourcing_spent(out), 4), "items": rows,
           "flagged": sum(bool(r["flags"]) for r in rows), "code_assigned": code_fields(out), "cross_check_problems": cross_checks(out),
           "dry_compile": dry_compile(out), "native_review": "not_reviewed_by_native_speaker"}
    (out / "approval_batch.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--cap-usd", type=float, default=6.0)
    ap.add_argument("--mock", action="store_true"); ap.add_argument("--only-assemble", action="store_true"); a = ap.parse_args()
    if a.cap_usd > 6.0: sys.exit("the owner's cap for slice authoring and sourcing is $6")
    out = Path(a.out).expanduser(); out.mkdir(parents=True, exist_ok=True)
    if not a.only_assemble:
        if not a.mock:
            sys.path.insert(0, str(REPO / "scripts")); from meta_pilot import preflight
            bad = preflight([OPUS, SONNET, GEMINI])
            if bad: sys.exit("preflight refused (no request sent): " + "; ".join(bad))
        author_all(out, a.cap_usd, a.mock)
    res = batch(out, a.cap_usd)
    print(json.dumps({"spent_usd": res["spent_usd"], "items": len(res["items"]), "flagged": res["flagged"],
                      "cross_check_problems": len(res["cross_check_problems"]), "dry_compile": f"{res['dry_compile']['ok']}/{res['dry_compile']['of']}"}))


if __name__ == "__main__":
    main()
