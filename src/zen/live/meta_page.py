"""meta-page/1: the M-META authoring observability page. Same stack as the live viewer: it reads a run's live/events.jsonl
(`request` events written by Client._log with full prompts, raw output, tokens, cost) plus authoring.jsonl / registry.jsonl /
alarms.jsonl / api_ledger.jsonl, and renders one self-contained HTML page (published privately as an artifact; also served
locally by `zen live`-style static open). Production labelling appears as aggregates only.
"""
from __future__ import annotations

import collections
import html
import json
from pathlib import Path
from typing import Any

from zen.live.fonts import font_css
from zen.meta import obligations as O
from zen.meta import validators as V

VERSION = "meta-page/1"


def _rows(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def collect(run: Path, cap_usd: float, callinfos: list[dict] | None = None, production: dict | None = None, total_items: dict | None = None) -> dict[str, Any]:
    recs = _rows(run / "authoring.jsonl"); reg = _rows(run / "registry.jsonl"); alarms = []
    for sub in [run] + [d for d in run.iterdir() if d.is_dir()]:
        alarms += [{**a, "run": sub.name} for a in _rows(sub / "alarms.jsonl")]
    ledger = _rows(run / "api_ledger.jsonl"); ev = _rows(run / "live/events.jsonl")
    req = {e["payload"].get("request", {}).get("ref"): e["payload"] for e in ev if e.get("type") == "request"}
    by_layer = collections.defaultdict(lambda: {"items": 0, "accepted": 0, "attempts": 0, "schema_fail": 0, "reviews": 0, "rejects": 0, "empty": 0, "truncated": 0, "refusal": 0})
    tmpl = collections.defaultdict(lambda: [0, 0]); reasons = collections.Counter()
    for r in recs:
        L = by_layer[r["layer"]]
        if r["role"] == "author":
            L["attempts"] += 1; tmpl[r["template"]][0] += 1
            if not r["schema_ok"]: L["schema_fail"] += 1; tmpl[r["template"]][1] += 1
            L["empty"] += r.get("empty", False); L["truncated"] += r.get("truncated", False); L["refusal"] += r.get("refusal", False)
        else:
            L["reviews"] += 1
            if r.get("verdict") == "reject": L["rejects"] += 1; reasons.update(r.get("reasons", []))
    for g in reg:
        by_layer[g["layer"]]["items"] += 1; by_layer[g["layer"]]["accepted"] += 1
    items = {g["layer"]: [] for g in reg}
    for g in reg: items[g["layer"]].append(g["item"])
    tools = items.get("tools", []); scen = items.get("scenarios", []); temps = items.get("situation_templates", [])
    overlaps = V.tool_overlaps([_obj("tools", t) for t in tools]) if tools else []
    dups = V.near_duplicates([(t.get("name", "?"), t.get("description", "")) for t in tools] + [(s.get("id"), s.get("name", "")) for s in scen])
    leaks = [x for t in temps for x in V.literal_leaks(_obj("situation_templates", t), {})]
    matrix, mprob = V.scenario_tool_matrix([_obj("scenarios", s) for s in scen], [_obj("tools", t) for t in tools]) if tools and scen else ({}, [])
    cov = collections.Counter((s.get("use_case_id"), s.get("id"), s.get("direction")) for s in scen)
    prompts = items.get("prompts", [])
    deps = [{"id": d["id"], "name": d["name"], "tools": d["tools"], "use_cases": d["use_cases"],
             "prompts": [{"kind": p["kind"], "version": p["version"], "sha": p.get("sha256", "")[:12], "text": p["text"],
                          "zen_coaching": V.behavioural_instructions(p["text"]) if p["kind"] == "zen_prompt" else []} for p in prompts if p["deployment_id"] == d["id"]]}
            for d in items.get("deployments", [])]
    spent = sum(float(r.get("cost_usd") or 0) for r in ledger)
    done = sum(v["items"] for v in by_layer.values()); tot = sum((total_items or {}).values()) or done
    proj = spent + (spent / done * (tot - done) if done else 0)
    lin = {}
    for r in recs:
        q = req.get(r["id"], {})
        lin.setdefault(r["item_id"], []).append({"id": r["id"], "role": r["role"], "profile": r["profile"], "family": r.get("family"), "template": r.get("template"),
                                                 "system": r.get("system"), "user": r.get("user"), "raw": r.get("raw_output"), "parsed": r.get("parsed"),
                                                 "schema_ok": r.get("schema_ok"), "fields": r.get("schema_fields"), "problems": r.get("problems"),
                                                 "retry_reason": r.get("retry_reason"), "verdict": r.get("verdict"), "reasons": r.get("reasons"),
                                                 "usage": r.get("usage"), "latency_s": r.get("latency_s"), "ledger_req": q.get("req_id"),
                                                 "stop": (q.get("response") or {}).get("finish")})
    return {"version": VERSION, "run": run.name, "layers": dict(by_layer), "templates": {k: {"attempts": a, "fail": f, "rate": round(f / a, 3) if a else 0} for k, (a, f) in tmpl.items()},
            "reject_reasons": reasons.most_common(10), "alarms": alarms, "overlaps": overlaps, "near_duplicates": dups, "literal_leaks": leaks,
            "matrix": matrix, "matrix_problems": mprob, "coverage": [list(k) + [v] for k, v in cov.items()], "deployments": deps,
            "reachability": O.REACHABILITY, "spend": {"spent_usd": round(spent, 6), "cap_usd": cap_usd, "projected_usd": round(proj, 6), "stop": proj > cap_usd},
            "lineage": lin, "registry": reg, "callinfos": callinfos or [], "production": production or {}}


def _obj(layer: str, d: dict):
    from zen.meta.schemas import LAYER_SCHEMAS
    return LAYER_SCHEMAS[layer].model_validate(d)


CSS = """:root{--bg:#fbfaf7;--fg:#1d1d1b;--mut:#6b6a66;--line:#e2dfd8;--card:#fff;--ok:#2f7d4f;--bad:#b3261e;--warn:#9a6700;--acc:#3b5bdb}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#161615;--fg:#ecebe6;--mut:#a3a19a;--line:#33322f;--card:#1f1f1d;--ok:#6cc08b;--bad:#f2867e;--warn:#e0b35a;--acc:#8ea6ff}}
:root[data-theme="dark"]{--bg:#161615;--fg:#ecebe6;--mut:#a3a19a;--line:#33322f;--card:#1f1f1d;--ok:#6cc08b;--bad:#f2867e;--warn:#e0b35a;--acc:#8ea6ff}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--fg);font:14px/1.5 'Noto Sans Devanagari','Noto Sans Tamil','Noto Sans Telugu','Noto Sans Kannada','Noto Sans Malayalam','Noto Sans Bengali',system-ui,-apple-system,Segoe UI,sans-serif;margin:0 auto;max-width:1240px;padding-block:16px;padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px));overflow-x:clip}
h1{font-size:22px;margin:8px 0}h2{font-size:16px;margin:24px 0 8px;border-bottom:1px solid var(--line);padding-bottom:4px}
.mut{color:var(--mut)}.ok{color:var(--ok)}.bad{color:var(--bad)}.warn{color:var(--warn)}
.tbl{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px}td,th{border-bottom:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}
details{background:var(--card);border:1px solid var(--line);border-radius:6px;margin:4px 0;padding:4px 8px}summary{cursor:pointer}
pre{white-space:pre-wrap;word-break:break-word;font-size:12px;background:var(--bg);padding:6px;border-radius:4px;max-height:360px;overflow:auto}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px}.tile{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:8px}
.tile b{font-size:20px;display:block}"""


def _e(x) -> str:
    return html.escape(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, indent=1, default=str))


def _tbl(head: list[str], rows: list[list]) -> str:
    return "<div class=tbl><table><tr>" + "".join(f"<th>{_e(h)}</th>" for h in head) + "</tr>" + "".join(
        "<tr>" + "".join(f"<td>{_e(c) if not (isinstance(c, str) and c.startswith('<')) else c}</td>" for c in r) + "</tr>" for r in rows) + "</table></div>"


def render(d: dict, title: str = "Metadata Authoring Monitor") -> str:
    sp = d["spend"]; al = d["alarms"]
    tiles = [("Items accepted", sum(v["accepted"] for v in d["layers"].values())), ("Author attempts", sum(v["attempts"] for v in d["layers"].values())),
             ("Alarms", len(al)), ("Spent / cap (USD)", f"{sp['spent_usd']:.4f} / {sp['cap_usd']:.2f}"), ("Projected (USD)", f"{sp['projected_usd']:.4f}"),
             ("CallInfos compiled", len(d["callinfos"]))]
    h = [f"<!doctype html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><meta name='claude:viewport-fit-sides' content='cover'><title>{_e(title)}</title><style>{font_css()}{CSS}</style></head><body>",
         f"<h1>{_e(title)}</h1><p class=mut>Run {_e(d['run'])} · {VERSION}. Mock-profile runs are deterministic programs, not model output: every item is status <b>mock</b> and cannot be approved. "
         "Nothing here is reviewed by a native speaker. Production labelling: aggregates only.</p>",
         "<div class=tiles>" + "".join(f"<div class=tile><span class=mut>{_e(k)}</span><b>{_e(str(v))}</b></div>" for k, v in tiles) + "</div>",
         f"<h2>Alarms {'(run stopped)' if al else ''}</h2>" + (_tbl(["run", "kind", "detail"], [[a["run"], f"<span class=bad>{_e(a['kind'])}</span>", a["detail"]] for a in al]) if al else "<p class=ok>None.</p>"),
         f"<p class=mut>Thresholds: schema failure > 20% on a template; reviewer rejection > 30% on a layer; projection over cap; any production text in an outgoing request. Spend projection stop: {'<b class=bad>STOP</b>' if sp['stop'] else '<span class=ok>within cap</span>'}.</p>",
         "<h2>Per-layer progress</h2>" + _tbl(["layer", "accepted items", "author attempts", "schema failures", "reviews", "rejections", "empty", "truncated", "refusals"],
                                              [[k, v["accepted"], v["attempts"], v["schema_fail"], v["reviews"], v["rejects"], v["empty"], v["truncated"], v["refusal"]] for k, v in sorted(d["layers"].items())]),
         "<h2>Schema failure rate per template</h2>" + _tbl(["template", "attempts", "failures", "rate"], [[k, v["attempts"], v["fail"], f"{v['rate']:.0%}"] for k, v in sorted(d["templates"].items())]),
         "<h2>Reviewer rejections: top reasons</h2>" + (_tbl(["reason", "n"], d["reject_reasons"]) if d["reject_reasons"] else "<p class=mut>None.</p>"),
         "<h2>Near-duplicates and tool overlaps</h2>" + _tbl(["kind", "detail"], [["overlap", o] for o in d["overlaps"]] + [["near-duplicate", f"{a} ~ {b} ({j})"] for a, b, j in d["near_duplicates"]] or [["-", "none"]]),
         "<h2>Literal leaks in situation templates</h2>" + _tbl(["leak"], [[x] for x in d["literal_leaks"]] or [["none"]]),
         "<h2>Catalog coverage: use case × scenario × direction</h2>" + _tbl(["use case", "scenario", "direction", "n"], d["coverage"]),
         "<h2>Scenario × tool matrix</h2>" + (_tbl(["scenario"] + sorted(next(iter(d["matrix"].values()), {})), [[s] + [r[t] or "" for t in sorted(r)] for s, r in d["matrix"].items()]) if d["matrix"] else "<p class=mut>No tools/scenarios yet.</p>")
         + (_tbl(["matrix problem"], [[p] for p in d["matrix_problems"]]) if d["matrix_problems"] else "<p class=ok>Every scenario completable; every tool used.</p>"),
         "<h2>Deployments and prompts</h2>" + "".join(
             f"<details><summary><b>{_e(x['id'])}</b> {_e(x['name'])} · {len(x['tools'])} tools · use cases {_e(', '.join(x['use_cases']))}</summary>"
             + "".join(f"<p>{_e(p['kind'])} v{p['version']} sha {_e(p['sha'])} {('<span class=bad>coaching: ' + _e(', '.join(p['zen_coaching'])) + '</span>') if p['zen_coaching'] else ''}</p><pre>{_e(p['text'])}</pre>" for p in x["prompts"])
             + "</details>" for x in d["deployments"]),
         "<h2>Sub-axis reachability (35)</h2>" + _tbl(["sub-axis", "how", "rule", "condition", "note"], [[k, v["how"], v["rule"], v["condition"], v.get("note", "")] for k, v in d["reachability"].items()]),
         "<h2>Compiled CallInfos (mock catalog)</h2>" + "".join(
             f"<details><summary>{_e(c['id'])} · {_e(c['deployment_id'])} · {_e(c['locale'])} · {_e(' → '.join(c['core']['composition']['scenarios']))} · {c['difficulty']['level']} · pair {_e(c['pair_id'])}</summary>"
             f"<p>prompts: {_e(c['prompt_versions'])}</p>" + _tbl(["set", "boundary", "sub-axes"], [[s["id"], s["boundary_step"], ", ".join(next(x['sub_axis'] for x in c['checkpoints'] if x['id'] == cid) for cid in s['checkpoints'])] for s in c["checkpoint_sets"]])
             + f"<p>plants: {_e([p['kind'] + '@' + p['step_id'] for p in c['plants']])}</p><pre>{_e(c['views']['caller_view'])}</pre></details>" for c in d["callinfos"]),
         "<h2>Language split</h2>" + _tbl(["locale", "CallInfos"], [[k, v] for k, v in collections.Counter(c["locale"] for c in d["callinfos"]).items()]),
         "<h2>Production aggregates (local dry run; not used until precision is hand-checked)</h2>" + (f"<pre>{_e({k: v for k, v in d['production'].items() if k != 'transitions'})}</pre>" + _tbl(["transition", "n"], list(d["production"].get("transitions", {}).items())) if d["production"] else "<p class=mut>Not run.</p>"),
         "<h2>Items: lineage, prompts and outputs</h2><p class=mut>Every attempt is kept. Click an item.</p>"]
    for item, rs in sorted(d["lineage"].items()):
        ok = any(r["role"] == "reviewer" and r["verdict"] == "accept" for r in rs)
        h.append(f"<details><summary>{_e(item)} · {len([r for r in rs if r['role']=='author'])} attempt(s) · {'<span class=ok>reviewed</span>' if ok else '<span class=bad>not accepted</span>'}</summary>")
        for r in rs:
            h.append(f"<details><summary>{_e(r['id'])} · {_e(r['role'])} · {_e(r['profile'])} ({_e(r['family'])}) · {('schema ok' if r['schema_ok'] else 'schema FAIL') if r['role']=='author' else 'verdict ' + str(r['verdict'])}</summary>"
                     f"<p class=mut>template {_e(r.get('template'))} · ledger request {_e(r.get('ledger_req'))} · stop {_e(r.get('stop'))} · usage {_e(r.get('usage'))} · {r.get('latency_s')}s</p>"
                     + (f"<p class=warn>retry reason: {_e(r['retry_reason'])}</p>" if r.get("retry_reason") else "")
                     + (f"<p class=bad>problems: {_e(r['problems'])} {_e(r['fields'])}</p>" if r.get("problems") or r.get("fields") else "")
                     + (f"<p>reasons: {_e(r['reasons'])}</p>" if r.get("reasons") else "")
                     + f"<b>system</b><pre>{_e(r['system'] or '')}</pre><b>user</b><pre>{_e(r['user'] or '')}</pre><b>raw output</b><pre>{_e(r['raw'] or '(empty)')}</pre></details>")
        h.append("</details>")
    h.append("</body></html>")
    return "".join(h)
