"""One self-contained HTML review page for an engine run: each accepted call with its transcript, the verified
evaluation opportunities shown at their decision points, logic-review findings and targets. Rejected attempts listed.
Usage: python scripts/review_page.py <run_name>"""
import html, json, sys
from pathlib import Path
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl

name = sys.argv[1]; R = Path("data/runs") / name
led = json.load(open(R / "ledger.json")); acc = {a["trace_id"]: a for a in led["accepted"]}
disc = {x["trace_id"]: x for f in sorted(x for x in R.glob("discovery_r*.json") if not x.name.endswith(".pre_mutation.json")) for x in json.load(open(f))}
logic = {x.get("trace_id"): x for f in sorted(R.glob("logic_r*.json")) for x in json.load(open(f))}
tax = {s.id: (a.name, s.name) for a in load_taxonomy().axes for s in a.sub_axes}
E = html.escape
css = """/* layout: one readable column of call cards; transcript rows tinted by speaker; opportunities as marked inserts */
:root{--bg:#f5f6f8;--card:#ffffff;--line:#dde1e8;--fg:#1d2330;--muted:#5a6475;--cust:#eaf1fd;--stt:#f1f2f4;--agent:#eaf7ee;--tool:#fdf3e1;--opp:#f3edfc;--oppbar:#6d43b8;--oppfg:#4e2a93;--lg:#fdf6dd;--tag:#e8ebf1;
--body:'Inter',system-ui,sans-serif;--head:'Space Grotesk','Inter',system-ui,sans-serif;--mono:ui-monospace,Menlo,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#13161b;--card:#1b1f26;--line:#2c323c;--fg:#e4e7ec;--muted:#9aa4b5;--cust:#1c283c;--stt:#21252c;--agent:#1a2c21;--tool:#30281a;--opp:#272035;--oppbar:#a582e6;--oppfg:#cdb4ff;--lg:#2f2a17;--tag:#2a3039;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#13161b;--card:#1b1f26;--line:#2c323c;--fg:#e4e7ec;--muted:#9aa4b5;--cust:#1c283c;--stt:#21252c;--agent:#1a2c21;--tool:#30281a;--opp:#272035;--oppbar:#a582e6;--oppfg:#cdb4ff;--lg:#2f2a17;--tag:#2a3039;color-scheme:dark}
body{font:14px/1.55 var(--body);background:var(--bg);color:var(--fg)}
main{max-width:980px;margin:auto;padding-block:16px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
h1,h2{font-family:var(--head);text-wrap:balance}h1{font-size:22px}h2{margin:.2em 0;font-size:17px;overflow-wrap:anywhere}
.call{background:var(--card);border:1px solid var(--line);border-radius:10px;margin:18px 0;padding:14px 16px;min-width:0}
.meta{color:var(--muted);font-size:13px;overflow-wrap:anywhere}.ev{padding:4px 8px;margin:3px 0;border-radius:6px;overflow-wrap:anywhere}
.cust{background:var(--cust)}.stt{background:var(--stt);color:var(--muted);font-size:12px}.agent{background:var(--agent)}
.tool{background:var(--tool);font-family:var(--mono);font-size:12px}.sys{color:var(--muted);font-size:12px}
.opp{border-left:4px solid var(--oppbar);background:var(--opp);margin:6px 0 10px 14px;padding:6px 10px;font-size:13px;overflow-wrap:anywhere}.opp b{color:var(--oppfg)}
.lg{background:var(--lg);padding:6px 10px;border-radius:6px;font-size:13px}.tag{display:inline-block;background:var(--tag);border-radius:4px;padding:0 6px;margin:1px;font-size:12px}"""
out = [f"<title>Generated Calls Review</title><meta name=\"claude:viewport-fit-sides\" content=\"cover\"><link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@600&display=swap\"><style>{css}</style><main>",
       f"<h1>{E(name)}: generated calls and their evaluation opportunities</h1><p class=meta>Status {E(str(led.get('status')))} · "
       f"{len(acc)} accepted of {led['attempts'] if isinstance(led['attempts'], int) else len(led['attempts'])} attempts. Opportunities are shown after the event the agent saw last "
       "before the decision (the checkpoint boundary). Synthetic data; not native-reviewed.</p>"]
ds = Dataset(name)
for t in read_jsonl(ds.raw, Trace):
    a = acc.get(t.trace_id)
    if not a:
        out.append(f"<div class=call><h2>{E(t.trace_id)} — rejected attempt</h2></div>"); continue
    ops = {}
    for v in disc.get(t.trace_id, {}).get("verified", []):
        ops.setdefault(v["boundary_event_id"], []).append(v)
    lr = logic.get(t.trace_id, {})
    out.append(f"<div class=call><h2>{E(t.trace_id)} · {E(t.language)} · {E(t.scenario_id)} · {E(t.mode)}</h2>"
               f"<div class=meta>outcome <b>{E(str(a['outcome']))}</b> · tools {E(a['tool_path'])} · phenomena {E(', '.join(a['phenomena']) or '-')} · "
               f"targets {E(', '.join(x['target'] + '=' + x['status'] for x in a['targets']) or '-')}</div>"
               f"<div class=meta>verified sub-axes: " + "".join(f"<span class=tag>{E(s)} {E(tax.get(s, ('', ''))[1])}</span>" for s in a["verified_sub_axes"]) + "</div>"
               f"<p class=lg>Logic review: <b>{E(str(lr.get('overall')))}</b> — {E(str(lr.get('summary', '')))}"
               + "".join(f"<br>· {E(f.get('event_id', ''))} {E(f.get('speaker', ''))} {E(f.get('kind', ''))}/{E(f.get('category', ''))}: {E(str(f.get('explanation') or f.get('note') or ''))}" for f in lr.get("findings", [])) + "</p>")
    for e in t.events:
        if e.type == "customer_speech": out.append(f"<div class='ev cust'><b>{E(e.id)} Customer:</b> {E(e.reference_text or '')}</div>")
        elif e.type == "stt_final": out.append(f"<div class='ev stt'>{E(e.id)} STT heard: {E(e.text or '')}" + (f" <b>[recognition error]</b>" if e.stt_errors else "") + "</div>")
        elif e.type == "agent_generated": out.append(f"<div class='ev agent'><b>{E(e.id)} Agent:</b> {E(e.raw_text or '')}</div>")
        elif e.type == "tool_call": out.append(f"<div class='ev tool'>{E(e.id)} → {E(e.tool_name or '')}({E(json.dumps(e.arguments, ensure_ascii=False))})</div>")
        elif e.type in ("tool_result", "tool_error"): out.append(f"<div class='ev tool'>{E(e.id)} ← {E(json.dumps(e.result if e.result is not None else e.error, ensure_ascii=False)[:400])}</div>")
        else: out.append(f"<div class='ev sys'>{E(e.id)} [{E(e.type)}]</div>")
        for v in ops.get(e.id, []):
            out.append(f"<div class=opp><b>Opportunity · {E(v['sub_axis_id'])} {E(tax.get(v['sub_axis_id'], ('', ''))[1])}</b> ({E(v.get('confidence', ''))}, {E(v.get('execution_scope', ''))})"
                       f"<br>Decision: {E(v.get('decision', ''))}<br>Required: {E(v.get('required', ''))}<br>Prohibited: {E(v.get('prohibited', ''))}"
                       f"<br>Why it discriminates: {E(v.get('why_discriminative', ''))}</div>")
    out.append("</div>")
dst = Path(sys.argv[2]) if len(sys.argv) > 2 else R / "export" / "review.html"; dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text("".join(out) + "</main>", encoding="utf-8")
print(dst)
