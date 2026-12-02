"""M-META authoring pilot (owner approval 2026-12-01: PILOT ONLY, hard cap $12, projection stop on).

5 items per layer from each candidate author (Opus, Sonnet, DeepSeek); the reviewer is always from a different family than the
author (DeepSeek reviews the Anthropic authors, Sonnet reviews DeepSeek). Every request goes through zen.providers Client
(api_ledger.jsonl per cell, live events). Inputs are references from the existing repo catalog and the owner-approved deployment
list; no production text is sent (privacy guard on every request).

Alarm handling in the pilot:
- projection over the $12 cap (pilot-wide) or production text in a request: STOP the whole pilot and report;
- schema failure > 20% or reviewer rejection > 30% in one (author, layer) cell: stop THAT cell and record it. Those rates are what
  the pilot measures; full authoring keeps the strict stop-the-run rule.

Usage: meta_pilot.py --out ~/zen_experiments/m-meta-pilot [--mock] [--cap-usd 12]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.meta import authoring as A  # noqa: E402
from zen.meta import validators as V  # noqa: E402

AUTHORS = {"engine-claude-opus": "litellm-deepseek-v4.1-flash", "litellm-sonnet": "litellm-deepseek-v4.1-flash",
           "litellm-deepseek-v4.1-flash": "litellm-sonnet"}
MOCK_AUTHORS = {"mock-meta-author": "mock-meta-reviewer"}
# owner option 2 (2026-12-01, after the DeepSeek canary was inconclusive): Opus and Sonnet author, Gemini reviews (advisory), and the
# OTHER Anthropic model must also accept for an item to pass on realism. Gemini is the agent family, so its verdict never decides alone.
OPTION2 = {"engine-claude-opus": ("litellm-gemini-3.7-flash", "litellm-sonnet"), "litellm-sonnet": ("litellm-gemini-3.7-flash", "engine-claude-opus")}
MOCK_OPTION2 = {"mock-meta-author": ("mock-meta-reviewer", "mock-meta-reviewer-reject")}
# owner decision 2026-12-01: per-layer authors (revisit after the re-pilot); reviewers per A5 (Gemini + the non-authoring Anthropic model)
LAYER_AUTHOR = {"use_cases": "engine-claude-opus", "prompts": "engine-claude-opus", "deployments": "engine-claude-opus",
                "situation_templates": "litellm-sonnet", "locale_phrasing": "litellm-sonnet", "unobserved_transitions": "litellm-sonnet",
                "tools": "litellm-sonnet", "scenarios": "litellm-sonnet"}
# re-pilot (owner 2026-12-01): the layers hit by LES-038..041 + locale phrasing; plus prompts-003 regenerated (discarded after LES-042)
REPILOT = [("tools", 5, None), ("scenarios", 5, None), ("situation_templates", 5, None), ("unobserved_transitions", 5, None),
           ("locale_phrasing", 5, None), ("prompts", 1, [2])]
LAYERS = ["coverage_map", "domain", "use_cases", "tools", "scenarios", "situation_templates", "unobserved_transitions", "deployments", "prompts", "locale_phrasing"]
N = 5


def refs() -> dict[str, list[str]]:
    cat = yaml.safe_load((REPO / "registries/domains/automotive/catalog.yaml").read_text())
    scen = [f"{s['id']} {s['name']} ({s['direction']}; use case {u['name']})" for u in cat["use_cases"] for s in u["scenarios"]]
    byid = {s['id']: f"{s['id']} '{s['name']}' ({s['direction']}, use case {u['name']})" for u in cat["use_cases"] for s in u["scenarios"]}   # LES-041
    tools = [t["name"] for t in yaml.safe_load((REPO / "registries/domains/automotive/tools.yaml").read_text())["tools"]]
    tr = [f"{t['from_scenario']} -> {t['to_scenario']}" for t in cat["transitions"]]
    deps = ["DEP-SERVICE dealer service line (AUT-04, AUT-06)", "DEP-SALES dealer sales line (AUT-01, AUT-02)", "DEP-RSA RSA helpline (AUT-05)",
            "DEP-FINANCE finance/collections (AUT-02)", "DEP-INSURANCE insurance/renewal (AUT-03)", "DEP-OEM-CARE OEM customer care (AUT-06)"]
    cm = json.loads((REPO / "registries/meta/domain_coverage_map_draft.json").read_text())["rows"]
    pick = [r for r in cm if r["required_by_owner"]]
    pick = [pick[i] for i in (0, 4, 6, 8, 11)] if len(pick) > 11 else pick[:N]
    return {"coverage_map": [json.dumps({k: r[k] for k in ("segment", "function", "status", "scenarios", "tool_classes", "family_production_calls", "evidence")}) for r in pick],
            "domain": ["automotive domain for Indian dealers, OEMs, lenders, insurers and RSA providers; use fictional brands"] * N,
            "use_cases": ["dealer sales", "dealer service", "OEM customer care", "finance/loans", "insurance/renewal"],
            "tools": [f"{x}. Existing tools (do not duplicate a capability): {', '.join(tools)}" for x in
                      ["loan account statement lookup", "insurance policy lookup", "insurance claim status", "warranty lookup", "search_kb (knowledge base search)"]],
            "scenarios": [scen[i] for i in (0, 20, 40, 50, 60)],
            "situation_templates": [scen[i] for i in (1, 21, 41, 51, 61)],
            "unobserved_transitions": [f"from {byid[t['from_scenario']]} to {byid[t['to_scenario']]}" for t in (cat["transitions"][i] for i in (0, 25, 50, 75, 100))],
            "deployments": deps[:5],
            "prompts": [f"{k} for {d}" for d, k in zip(deps, ["production_prompt", "zen_prompt", "production_prompt", "zen_prompt", "production_prompt"])],
            "locale_phrasing": ["hi-IN", "ta-IN", "hi-IN", "ta-IN", "hi-IN"]}


def preflight(profiles: list[str]) -> list[str]:
    """LES-031: build every client before any paid request; a config refusal (hold, pinning, allowlist) stops the pilot at $0."""
    from zen.providers.base import make_client
    out = []
    for p in dict.fromkeys(profiles):
        try: make_client(p, cache=False)
        except Exception as e:  # noqa: BLE001
            out.append(f"{p}: {type(e).__name__}: {e}")
    return out


def ledger_rows(out: Path) -> list[dict]:
    rows = []
    for f in out.rglob("api_ledger.jsonl"):
        rows += [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--mock", action="store_true")
    ap.add_argument("--cap-usd", type=float, default=12.0); ap.add_argument("--items", type=int, default=N)
    ap.add_argument("--option2", action="store_true", help="owner option 2 (A5): Gemini AND the non-authoring Anthropic model must accept")
    ap.add_argument("--repilot", action="store_true", help="owner 2026-12-01: REPILOT layers with LAYER_AUTHOR"); a = ap.parse_args()
    if a.repilot: return repilot(a)
    out = Path(a.out).expanduser(); out.mkdir(parents=True, exist_ok=True)
    if a.option2:
        plan = MOCK_OPTION2 if a.mock else OPTION2
        authors = {au: r[0] for au, r in plan.items()}; second = {au: r[1] for au, r in plan.items()}
    else:
        authors = MOCK_AUTHORS if a.mock else AUTHORS; second = {}
    for au, rv in authors.items():
        f = A.check_families(au, rv)
        if f: sys.exit("; ".join(f))
    bad = preflight(list(authors) + list(authors.values()) + list(second.values()))
    if bad: sys.exit("preflight refused (no request sent): " + "; ".join(bad))
    R = refs(); total = len(authors) * len(LAYERS) * a.items; done = [0]

    def projector():
        sp = sum(float(r.get("cost_usd") or 0) for r in ledger_rows(out))
        proj = sp + (sp / done[0] * (total - done[0]) if done[0] else 0)
        return sp, proj, a.cap_usd

    status: dict = {}
    for layer in LAYERS:                                  # layer-major so a stop leaves every author compared on the same layers
        for au, rv in authors.items():
            cell = out / au / layer
            run = A.Run(layer=layer, author=au, reviewer=rv, run_dir=cell, cap_usd=a.cap_usd, n_items=a.items, refs=R[layer], projector=projector,
                        second_reviewer=second.get(au))
            try:
                res = A.run_sync(run); status[f"{au}/{layer}"] = {"status": "done", "items": [r["status"] for r in res]}
            except A.AlarmStop as e:
                status[f"{au}/{layer}"] = {"status": "alarm", "alarm": e.alarm}
                if e.alarm["kind"] in ("projection_over_cap", "production_text_in_request"):
                    (out / "pilot_status.json").write_text(json.dumps(status, indent=1, default=str)); print("PILOT STOPPED:", e); report(out, authors, a.cap_usd); return
            except Exception as e:  # noqa: BLE001  transport errors are recorded, not hidden
                status[f"{au}/{layer}"] = {"status": "error", "error": f"{type(e).__name__}: {e}"[:400]}
            done[0] += a.items
            (out / "pilot_status.json").write_text(json.dumps(status, indent=1, default=str))
            sp, proj, cap = projector(); print(f"{layer:24s} {au:30s} {status[f'{au}/{layer}']['status']:6s} spent ${sp:.3f} proj ${proj:.3f}", flush=True)
    report(out, authors, a.cap_usd)


def repilot(a) -> None:
    out = Path(a.out).expanduser(); out.mkdir(parents=True, exist_ok=True)
    other = {"engine-claude-opus": "litellm-sonnet", "litellm-sonnet": "engine-claude-opus", "mock-meta-author": "mock-meta-reviewer"}
    plan = [(layer, ("mock-meta-author" if a.mock else LAYER_AUTHOR[layer]), n, idx) for layer, n, idx in REPILOT]
    first = "mock-meta-reviewer" if a.mock else "litellm-gemini-3.7-flash"
    bad = preflight(sorted({p for _, au, _, _ in plan for p in (au, first, other[au])}))
    if bad: sys.exit("preflight refused (no request sent): " + "; ".join(bad))
    R = refs(); total = sum(n for _, _, n, _ in plan); done = [0]

    def projector():
        sp = sum(float(r.get("cost_usd") or 0) for r in ledger_rows(out))
        return sp, sp + (sp / done[0] * (total - done[0]) if done[0] else 0), a.cap_usd
    status = {}
    for layer, au, n, idx in plan:
        refs_ = [R[layer][i] for i in idx] if idx else R[layer]
        run = A.Run(layer=layer, author=au, reviewer=first, run_dir=out / au / layer, cap_usd=a.cap_usd, n_items=n, refs=refs_, projector=projector,
                    second_reviewer=other[au])
        try:
            res = A.run_sync(run); status[f"{au}/{layer}"] = {"status": "done", "items": [r["status"] for r in res]}
        except A.AlarmStop as e:
            status[f"{au}/{layer}"] = {"status": "alarm", "alarm": e.alarm}
            if e.alarm["kind"] in ("projection_over_cap", "production_text_in_request"):
                (out / "pilot_status.json").write_text(json.dumps(status, indent=1, default=str)); print("PILOT STOPPED:", e); return
        except Exception as e:  # noqa: BLE001
            status[f"{au}/{layer}"] = {"status": "error", "error": f"{type(e).__name__}: {e}"[:400]}
        done[0] += n
        (out / "pilot_status.json").write_text(json.dumps(status, indent=1, default=str))
        sp, proj, cap = projector(); print(f"{layer:24s} {au:30s} {status[f'{au}/{layer}']['status']:6s} spent ${sp:.3f} proj ${proj:.3f}", flush=True)


def _tokens(x) -> set:
    return set(re.findall(r"[a-z]{3,}", json.dumps(x, ensure_ascii=False).lower()))


def report(out: Path, authors: dict, cap: float) -> dict:
    rows = []
    for au in authors:
        for layer in LAYERS:
            d = out / au / layer
            recs = [json.loads(l) for l in (d / "authoring.jsonl").read_text().splitlines()] if (d / "authoring.jsonl").exists() else []
            reg = [json.loads(l)["item"] for l in (d / "registry.jsonl").read_text().splitlines()] if (d / "registry.jsonl").exists() else []
            led = [json.loads(l) for l in (d / "api_ledger.jsonl").read_text().splitlines()] if (d / "api_ledger.jsonl").exists() else []
            auth = [r for r in recs if r["role"] == "author"]
            revs = [r for r in recs if r["role"] == "reviewer" and r.get("verdict") in ("accept", "reject")]       # parsed verdicts only
            rev2 = [r for r in recs if r["role"] == "reviewer2" and r.get("verdict") in ("accept", "reject")]
            parse_fail = sum(1 for r in recs if r["role"] in ("reviewer", "reviewer2") and r.get("parse_ok") is False)
            first_by = {r["item_id"]: r for r in revs}
            for r in rev2: r["disagrees_with_first"] = r["item_id"] in first_by and first_by[r["item_id"]].get("verdict") != r.get("verdict")
            items = sorted({r["item_id"] for r in auth})
            first = [r for r in auth if r["attempt"] == 1]
            final_ok = [i for i in items if any(r["item_id"] == i and r["schema_ok"] for r in auth)]
            texts = [(str(k), json.dumps({kk: vv for kk, vv in it.items() if kk not in ("prov", "_prov")}, ensure_ascii=False)) for k, it in enumerate(reg)]
            dups = V.near_duplicates(texts, 0.6)
            toks = [_tokens(t) for _, t in texts]
            uniq = round(len(set().union(*toks)) / max(1, sum(len(t) for t in toks)), 3) if toks else None
            real = [r.get("realism") for r in revs if isinstance(r.get("realism"), (int, float))]
            served = sorted({str(r.get("served_model") or r.get("model")) for r in led})
            rows.append({"author": au, "reviewer": authors[au], "layer": layer, "items": len(items), "attempts": len(auth),
                         "schema_pass_first": round(sum(r["schema_ok"] for r in first) / len(first), 3) if first else None,
                         "schema_pass_final": round(len(final_ok) / len(items), 3) if items else None,
                         "reviewed": len(revs), "reviewer_reject": round(sum(r.get("verdict") == "reject" for r in revs) / len(revs), 3) if revs else None,
                         "realism_mean": round(sum(real) / len(real), 2) if real else None, "near_dup_pairs": len(dups), "unique_token_ratio": uniq,
                         "cost_usd": round(sum(float(r.get("cost_usd") or 0) for r in led), 4),
                         "tokens_in": sum(int(r.get("input_tokens") or 0) for r in led), "tokens_out": sum(int(r.get("output_tokens") or 0) for r in led),
                         "served_models": served, "review_parse_failures": parse_fail,
                         "review_failed_items": sum(1 for it in reg if (it.get("prov") or it.get("_prov") or {}).get("status") == "review_failed"), "second_reviewer_reject": round(sum(r.get("verdict") == "reject" for r in rev2) / len(rev2), 3) if rev2 else None,
                         "accepted_by_both": sum(1 for it in reg if (it.get("prov") or it.get("_prov") or {}).get("status") in ("reviewed", "mock")) if rev2 else None,
                         "disagreements": [{"item": r["item_id"], "first": next((x.get("verdict") for x in revs if x["item_id"] == r["item_id"]), None), "second": r.get("verdict"),
                                            "first_realism": next((x.get("realism") for x in revs if x["item_id"] == r["item_id"]), None), "second_realism": r.get("realism"),
                                            "second_reasons": r.get("reasons", [])[:2]} for r in rev2 if r.get("disagrees_with_first")], "top_reject_reasons": [x for r in revs if r.get("verdict") == "reject" for x in r.get("reasons", [])][:3],
                         "problems": sorted({p for r in auth for p in (r.get("problems") or [])})[:3]})
    spent = sum(r["cost_usd"] for r in rows)
    rep = {"cap_usd": cap, "spent_usd": round(spent, 4), "rows": rows}
    (out / "pilot_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    return rep


if __name__ == "__main__":
    main()
