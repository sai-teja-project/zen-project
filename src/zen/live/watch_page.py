"""live-view/2 /watch: a lightweight, auto-refreshing plain-HTML page for live review (no JS, no stream, < 200 KB).
Newest calls first. The current call shows: scenario, language, plants, pending beat; each turn as caller said -> STT heard (diff
marked) -> agent final text with a provenance badge; tool calls (arguments, short result); every gate pass/fail with rule, evidence
and retry count; commitments open/fulfilled; required workflow steps done/missing; world-consistency alerts; running cost.
Finished calls show the verdict, the first failing check and its source (provisional; the full attribution is in diagnostics)."""
from __future__ import annotations

import html
import json
import re
import threading
from pathlib import Path

MAX_BYTES = 190_000
REFRESH_S = 5
_cache: dict = {}
_lock = threading.Lock()
E = lambda x: html.escape(str(x if x is not None else ""))


from zen.live.fonts import PLACEHOLDER, font_css  # noqa: E402  (owner fix 7: inlined Indic fonts)


def _short(x, n=160) -> str:
    s = x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, default=str)
    return s if len(s) <= n else s[:n] + "…"


def _diff(a: str, b: str) -> str:
    from zen.live.diagnostics import word_diff
    out = []
    for op, t in word_diff(a or "", b or ""):
        out.append(E(t) if op == "=" else f"<del>{E(t)}</del>" if op == "-" else f"<ins>{E(t)}</ins>")
    return " ".join(out)


def _calls(ev: list[dict]) -> dict[str, list[dict]]:
    by: dict[str, list[dict]] = {}
    for e in ev:
        if e.get("call_id"): by.setdefault(e["call_id"], []).append(e)
    return by


def _source(evs: list[dict]) -> tuple[str, str]:
    """(first failing check, provisional source)."""
    gr = [e for e in evs if e.get("type") == "gate_result"]
    g = ((gr[-1].get("payload") or {}).get("stored_gates") or {}) if gr else {}
    if not g:
        return "-", "-"
    first = sorted(g)[0]
    if "per_turn" in g:
        r = str((g["per_turn"] or [""])[0]); first = "per_turn: " + r[:120]
        return first, "caller" if r.startswith("customer") else "agent (per-turn gate; check for a gate false positive)"
    if "realisation" in g or "runner_error" in g:
        return first, "engine"
    if first == "audit" or set(g) == {"audit"}:
        return "audit: " + str((g.get("audit") or [""])[0])[:120], "audit finding (agent or caller; see diagnostics)"
    return f"{first}: {str((g[first] or [''])[0])[:120]}", "gate (agent unless shown as a false positive in diagnostics)"


def _current(pid: str, evs: list[dict]) -> str:
    from zen.engine.audit_gate import policy_context
    from zen.engine.question_kinds import kinds
    from zen.live.diagnostics import STEP_RX, _commit_kinds, KIND_TOOLS, IDV, _flat
    plan = next(((e.get("payload") or {}) for e in evs if e.get("type") == "plan"), {})
    beats = next((((e.get("payload") or {}).get("beats")) for e in evs if e.get("type") == "storyline"), []) or []
    done = {(e.get("payload") or {}).get("beat", {}).get("k") for e in evs if e.get("type") == "decision" and (e.get("payload") or {}).get("what") == "beat_check" and (e.get("payload") or {}).get("advanced")}
    pending = next((b for b in beats if b.get("k") not in done), None)
    sysp = next((((e.get("payload") or {}).get("request") or {}).get("system") for e in evs if e.get("type") == "request" and e.get("role") == "agent"
                 and isinstance((e.get("payload") or {}).get("request"), dict) and e["payload"]["request"].get("system")), "") or ""
    cost = sum(float(((e.get("payload") or {}).get("cost") or {}).get("usd") or 0) for e in evs if e.get("type") == "request")
    h = [f"<h2>Current call {E(pid)}</h2><p><b>{E(plan.get('archetype'))}</b> · {E(plan.get('language'))} · {E(plan.get('direction'))} · "
         f"plants: {E(', '.join(c.get('condition', '') for c in plan.get('conditions') or []) or 'none')} · pending beat: "
         f"<b>{E((pending or {}).get('kind') or 'none')}</b> {E((pending or {}).get('line') or '')} · cost so far <b>${cost:.3f}</b></p>"]
    # timeline
    rows = []; agent_texts = []; tools_called = []; turn_badge: dict = {}
    for e in evs:
        p = e.get("payload") if isinstance(e.get("payload"), dict) else {}
        if e.get("type") == "tighten" and p.get("verdict") == "accepted": turn_badge[e.get("turn")] = "tightener"
        if e.get("type") == "decision" and p.get("what") == "loanword_normaliser" and p.get("changes") and e.get("turn") not in turn_badge:
            turn_badge.setdefault(("n", e.get("turn")), "normaliser")
    said = None
    for e in evs:
        t, p = e.get("type"), (e.get("payload") if isinstance(e.get("payload"), dict) else {})
        if t == "caller_said":
            said = p.get("text"); bi = p.get("barge_in")
            rows.append(f"<div class=c>CALLER t{E(e.get('turn'))}" + (f" [barge-in: interrupted agent turn {E(bi.get('interrupted_agent_turn'))}]" if isinstance(bi, dict) else "") + f": {E(said)}</div>")
        elif t == "stt_heard":
            heard = p.get("text")
            rows.append(f"<div class=s>STT heard{' <b>[PLANTED]</b>' if p.get('planted') else ''}: "
                        + (_diff(said or "", heard or "") if heard != said else E(heard) + " <i>(unchanged)</i>") + "</div>")
        elif t == "agent_said":
            k = e.get("turn"); badge = turn_badge.get(k) or turn_badge.get(("n", k)) or "model"
            agent_texts.append((k, p.get("text") or ""))
            rows.append(f"<div class=a>AGENT t{E(k)} <span class=b>{badge}</span>{' (attempt ' + E(p.get('attempt')) + ')' if (p.get('attempt') or 1) > 1 else ''}: {E(p.get('text'))}</div>")
        elif t == "tool_call": tools_called.append((e.get("turn"), p.get("name"))); rows.append(f"<div class=t>→ {E(p.get('name'))}({E(_short(p.get('arguments'), 200))})</div>")
        elif t in ("tool_result", "tool_error"):
            rows.append(f"<div class=t>← {E(p.get('name'))} {'<b>ERROR</b> ' + E(_short(p.get('error'))) if t == 'tool_error' else E(_short(p.get('result')))}</div>")
        elif t == "gate_eval":
            fails = p.get("new_failures") if "new_failures" in p else p.get("failures")
            if p.get("who") == "end_of_call":
                rows.append(f"<div class=g>END-OF-CALL GATES: {'<b>FAIL</b> ' + E(_short(fails, 300)) if fails else 'pass'}</div>")
            elif fails:
                rows.append(f"<div class=g>GATE <b>FAIL</b> {E(p.get('who'))} t{E(e.get('turn'))} attempt {E(p.get('attempt'))}: "
                            + "; ".join(f"<b>{E(g)}</b>: {E(_short(v[0] if v else '', 220))}" for g, v in (fails or {}).items()) + "</div>")
            else:
                rows.append(f"<div class=gp>gate pass {E(p.get('who'))} t{E(e.get('turn'))} attempt {E(p.get('attempt'))}</div>")
        elif t == "adjudication":                                 # amendment 12: a semantic flag and its 3 votes
            keep = p.get("decision") == "keep"
            rows.append(f"<div class={'g' if keep else 'gp'}>ADJUDICATED {E(p.get('stage'))} <b>{E(p.get('gate'))}</b> {E(p.get('attempt_id') or p.get('event') or '')}: "
                        f"<b>{'KEPT (real error)' if keep else 'CLEARED (false positive)'}</b> votes {E(p.get('tally'))} · "
                        + E(_short(" | ".join(v.get('reason') or '' for v in (p.get('votes') or [])), 360)) + "</div>")
        elif t == "retry": rows.append(f"<div class=g>retry {E(p.get('who'))} → attempt {E(p.get('attempt'))}</div>")
        elif t == "tighten" and p.get("verdict"): rows.append(f"<div class=g>tightener {E(p.get('verdict'))} ({E(p.get('reason'))})</div>")
        elif t == "audit" and p.get("stage") == "parse": rows.append(f"<div class=g>AUDIT findings: {E(_short(p.get('parsed'), 400)) or 'none'}</div>")
        elif t == "exception": rows.append(f"<div class=x>EXCEPTION {E(p.get('where'))}: {E(p.get('type'))}: {E(_short(p.get('message'), 200))}</div>")
        elif t == "privacy_guard": rows.append(f"<div class=x>PRIVACY GUARD refused a request ({E(len(p.get('hits') or []))} strings)</div>")
    # commitments
    com = []
    for k, txt in agent_texts:
        for c in _commit_kinds(txt):
            ok = any(n in KIND_TOOLS.get(c["kind"], set()) and (tk is None or tk >= k - 1) for tk, n in tools_called)
            com.append(f"<li>t{E(k)} {E(c['kind'])} {E(c['form'])}: <b>{'fulfilled' if ok else 'OPEN'}</b></li>")
    # workflow
    pc = policy_context(sysp) if sysp else ""; wf = []
    for kind, rx in STEP_RX.items():
        if pc and rx.search(pc):
            want = {"identity_confirmation": "identity", "safety_check": "safety", "consent_before_chargeable_action": "consent"}.get(kind)
            hit = next((k for k, txt in agent_texts if want and want in kinds(txt)), None)
            wf.append(f"<li>{E(kind)}: <b>{'done (t' + str(hit) + ')' if hit is not None else ('missing' if want else 'see diagnostics')}</b></li>")
    # world alerts
    init = next(((e.get("payload") or {}) for e in evs if e.get("type") == "sandbox_init"), {})
    known = {re.sub(r"[\s-]", "", v.upper()) for v in _flat(init).values()}
    for e in evs:
        if e.get("type") == "tool_result": known |= {re.sub(r"[\s-]", "", v.upper()) for v in _flat((e.get("payload") or {}).get("result")).values()}
    alerts = []
    sync = next(((e.get("payload") or {}) for e in evs if e.get("type") == "decision" and (e.get("payload") or {}).get("what") == "caller_view_sync_check"), None)
    if sync and sync.get("mismatches"): alerts.append(f"caller view ≠ sandbox: {E(_short(sync['mismatches'], 200))}")
    for e in evs:
        if e.get("type") in ("caller_said", "agent_said"):
            for m in IDV.finditer((e.get("payload") or {}).get("text") or ""):
                n = re.sub(r"[\s-]", "", m.group(0).upper())
                if not any(n in k for k in known): alerts.append(f"{E(e.get('role'))} t{E(e.get('turn'))} said <b>{E(m.group(0))}</b>: not in its records or tool results")
    h.append(f"<h3>Commitments</h3><ul>{''.join(com) or '<li>none yet</li>'}</ul><h3>Workflow steps</h3><ul>{''.join(wf) or '<li>none parsed yet</li>'}</ul>"
             f"<h3>World alerts</h3><ul>{''.join('<li>' + a + '</li>' for a in alerts[:20]) or '<li>none</li>'}</ul><h3>Turns</h3>")
    return "".join(h), rows


CSS = ("body{font:14px/1.4 'Noto Sans Devanagari','Noto Sans Tamil','Noto Sans Telugu','Noto Sans Kannada','Noto Sans Malayalam','Noto Sans Bengali',system-ui,sans-serif;margin:12px;background:#fff;color:#111}@media(prefers-color-scheme:dark){body{background:#161615;color:#eee}}"
       "div{margin:2px 0;padding:2px 6px;border-left:3px solid #ccc}.c{border-color:#9a6700}.s{border-color:#999;color:#666}.a{border-color:#2f5bd3}"
       ".t{border-color:#666;font-family:monospace;font-size:12px}.g{border-color:#b3261e}.gp{border-color:#1f7a4d;color:#1f7a4d;font-size:12px}"
       ".x{border-color:#b3261e;background:#fde}.b{border:1px solid;border-radius:8px;padding:0 5px;font-size:11px}del{background:#f5c2c0}ins{background:#bfe8cf}"
       "table{border-collapse:collapse}td,th{border-bottom:1px solid #ccc;padding:2px 6px;text-align:left}")


def render_static(run: Path, title: str) -> str:
    """the same page as a published snapshot (no auto-refresh link back to the VM; theme tokens for the artifact viewer)."""
    from zen.live.events import dehome
    import time as _t
    h = render(run)
    h = h.replace(f"<meta http-equiv=refresh content={REFRESH_S}>", "").replace("<title>Zen watch</title>", f"<title>{title}</title>")
    h = h.replace(f" · refreshes every {REFRESH_S}s · full detail: <a href='/'>viewer</a>", f" · snapshot {_t.strftime('%H:%M:%S UTC', _t.gmtime())}; republished after each call")
    h = h.replace("margin:12px;background:#fff;color:#111}@media(prefers-color-scheme:dark){body{background:#161615;color:#eee}}",
                  "margin:0;padding:12px max(16px,env(safe-area-inset-left,0px));background:#fff;color:#111;overflow-x:clip}"
                  "@media(prefers-color-scheme:dark){:root:not([data-theme=light]) body{background:#161615;color:#eee}}:root[data-theme=dark] body{background:#161615;color:#eee}"
                  "div,td{overflow-wrap:anywhere}")
    from zen.live.events import mask_endpoints
    return mask_endpoints(dehome(h))


def render(run: Path) -> str:
    from zen.live.events import read
    run = Path(run).expanduser(); f = run / "live" / "events.jsonl"
    key = (str(run), f.stat().st_size if f.exists() else 0)
    with _lock:
        if _cache.get("key") == key:
            return _cache["html"]
    ev = read(run); by = _calls(ev)
    order = sorted(by, key=lambda c: max(e.get("ts") or 0 for e in by[c]), reverse=True)   # ts, not seq: seq restarts per process
    finished = {c for c in by if any(e.get("type") == "verdict" for e in by[c])}
    engine_fail = {c: next(e for e in reversed(by[c]) if e.get("type") == "exception" and (e.get("payload") or {}).get("where") == "realisation")
                   for c in by if c not in finished and any(e.get("type") == "exception" and (e.get("payload") or {}).get("where") == "realisation"
                                                             and (e.get("ts") or 0) >= max((x.get("ts") or 0) for x in by[c] if x.get("type") == "plan") for e in by[c])}
    cur = order[0] if order and order[0] not in finished and order[0] not in engine_fail else None   # newest call, if still running
    stale = [c for c in order[1:] if c not in finished and c not in engine_fail]  # abandoned attempts (stopped runs): listed, not current
    comp = next(((e.get("payload") or {}) for e in reversed(ev) if e.get("type") == "completeness"), None)
    total = sum(float(((e.get("payload") or {}).get("cost") or {}).get("usd") or 0) for e in ev if e.get("type") == "request")
    _man = next(((e.get("payload") or {}) for e in reversed(ev) if e.get("type") == "run_manifest"), {})
    gov = {"cap_usd": ((_man.get("args") or {}).get("budget_usd"))} if (_man.get("args") or {}).get("budget_usd") else {}   # the run budget, not a model-check reservation
    head = (f"<!doctype html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            f"<meta http-equiv=refresh content={REFRESH_S}><title>Zen watch</title><style>{PLACEHOLDER}{CSS}</style></head><body>"
            f"<h1>Zen watch · {E(run.name)}</h1><p>{len(by)} calls · {len(finished)} finished · running cost <b>${total:.3f}</b>"
            f"{' of $' + E(gov.get('cap_usd')) + ' cap' if gov.get('cap_usd') else ''} · {len(ev)} events · "
            + (f"completeness: <b>{'COMPLETE' if comp.get('ok') else 'INCOMPLETE'}</b>" if comp else "completeness: not checked yet")
            + f" · refreshes every {REFRESH_S}s · full detail: <a href='/'>viewer</a></p>")
    body = ""
    rows: list[str] = []
    if cur:
        ev_c = by[cur]; starts = [i for i, e in enumerate(ev_c) if e.get("type") == "plan"]
        ev_c = ev_c[starts[-1]:] if starts else ev_c                         # the latest attempt only (stopped attempts keep their own events)
        top, rows = _current(cur, ev_c)
        if len(starts) > 1: top += f"<p><i>attempt {len(starts)} of this call; {len(starts) - 1} earlier attempt(s) stopped (kept in the record)</i></p>"
        body += top
    dc = next(((e.get("payload") or {}) for e in reversed(ev) if e.get("type") == "decision" and (e.get("payload") or {}).get("what") == "drift_check"), None)
    if dc:
        head += (f"<p>Adjudicator drift check (start of run, {E(dc.get('items'))} labelled flags): recall <b>{E(dc.get('recall'))}</b> · "
                 f"specificity <b>{E(dc.get('specificity'))}</b> · <b>{'PASS' if dc.get('pass') else 'STOP (below 0.90)'}</b></p>")
    fin = ["<h2>Finished calls (newest first)</h2><table><tr><th>call</th><th>verdict</th><th>first failing check</th><th>source</th><th>flags kept / cleared</th></tr>"]
    for c in order:
        if c not in finished: continue
        v = [(e.get("payload") or {}) for e in by[c] if e.get("type") == "verdict"][-1]
        first, src = _source(by[c])
        adj = [(e.get("payload") or {}) for e in by[c] if e.get("type") == "adjudication"]
        fl = f"{sum(1 for a in adj if a.get('decision') == 'keep')} / {sum(1 for a in adj if a.get('decision') == 'clear')}" if adj else "-"
        fin.append(f"<tr><td>{E(c)}</td><td>{E(v.get('status'))}</td><td>{E(first)}</td><td>{E(src)}</td><td>{E(fl)}</td></tr>")
    for c, ex in engine_fail.items():
        p_ = ex.get("payload") or {}
        fin.append(f"<tr><td>{E(c)}</td><td>engine failure</td><td>{E(p_.get('type'))}: {E(_short(p_.get('message'), 120))}</td><td>engine</td></tr>")
    for c in stale:
        fin.append(f"<tr><td>{E(c)}</td><td>not finished (earlier attempt, stopped)</td><td>-</td><td>-</td></tr>")
    fin.append("</table>")
    tail = "".join(fin) + "</body></html>"
    # size cap: keep the newest turns of the current call
    def assemble(mid: str) -> str:           # only the fonts of scripts on the page count against the size limit
        return head.replace(PLACEHOLDER, font_css(head + mid), 1) + mid

    n = len(rows); page = assemble(body + "".join(rows) + tail)
    while len(page.encode()) > MAX_BYTES and n > 10:
        n = int(n * 0.8)
        page = assemble(body + f"<p><i>{len(rows) - n} earlier lines hidden to keep this page small; see the viewer.</i></p>" + "".join(rows[-n:]) + tail)
    with _lock:
        _cache.update(key=key, html=page)
    return page
