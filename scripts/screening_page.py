"""Blind review page for a screening run (spoken conversation + collapsible readable trace). Method-blind.
Usage: python scripts/screening_page.py <run_dir> <out.html>"""
import html, json, sys
from pathlib import Path
run, out = Path(sys.argv[1]), Path(sys.argv[2])
p = json.loads((run / "blind_review" / "review_packet.json").read_text())
E = html.escape
css = """:root{--bg:#f6f7f9;--card:#fff;--line:#dfe3ea;--fg:#1c2230;--muted:#5b6578;--cust:#e9f0fc;--agent:#ecf7ef;--cut:#9a5b00;--acc:#3b5bdb;
--body:'Noto Sans','Noto Sans Devanagari',system-ui,sans-serif;--head:'Space Grotesk','Noto Sans',system-ui,sans-serif;--mono:ui-monospace,Menlo,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#12151a;--card:#1a1e25;--line:#2c323c;--fg:#e5e8ee;--muted:#9aa4b5;--cust:#1b2638;--agent:#18291f;--cut:#e0a64a;--acc:#8ea4ff;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#12151a;--card:#1a1e25;--line:#2c323c;--fg:#e5e8ee;--muted:#9aa4b5;--cust:#1b2638;--agent:#18291f;--cut:#e0a64a;--acc:#8ea4ff;color-scheme:dark}
body{background:var(--bg);color:var(--fg);font:15px/1.6 var(--body)}
main{max-width:900px;margin:auto;padding-block:20px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
h1,h2,h3{font-family:var(--head);text-wrap:balance}h1{font-size:24px;margin:0 0 6px}h2{font-size:19px;margin:28px 0 6px}h3{font-size:16px;margin:0 0 8px}
.lead,.meta{color:var(--muted);font-size:13.5px}.sit{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px;font-size:13.5px}
.call{background:var(--card);border:1px solid var(--line);border-radius:10px;margin:14px 0;padding:14px 16px;min-width:0}
.turn{display:grid;grid-template-columns:84px 1fr;gap:10px;padding:6px 10px;border-radius:8px;margin:4px 0}
.turn .who{font-size:12px;color:var(--muted);padding-top:2px;text-transform:uppercase;letter-spacing:.04em}
.c{background:var(--cust)}.a{background:var(--agent)}.dash{color:var(--cut);font-weight:600}
details{margin-top:10px}summary{cursor:pointer;color:var(--acc);font-size:13.5px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.5 var(--mono);background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:10px;max-height:480px;overflow:auto}
ul{padding-left:20px}"""
o = [f"<title>Zen Screening v1</title><meta name='claude:viewport-fit-sides' content='cover'>"
     "<link rel='stylesheet' href='https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600&family=Noto+Sans+Devanagari:wght@400;600&family=Space+Grotesk:wght@600&display=swap'>"
     f"<style>{css}</style><main><h1>Zen generation screening v1: nine Hindi calls</h1>"
     "<p class=lead>Three business situations, each realised by three generation methods. Calls are shown under neutral codes in random order; "
     "the method key is kept separately. Spoken view shows only what the customer said and the agent speech the customer actually heard "
     "(— marks where the agent was cut off). The readable trace below each call adds recognition, cut-off text, tool calls and runtime events. "
     "Synthetic data; not native-reviewed.</p>"]
for s in p["situations"]:
    st = s["situation"]
    o.append(f"<h2>{E(st['title'])}</h2><div class=sit><b>Situation {E(st['id'])}</b> · {E(st['archetype'])} · {E(st['language'])}<br>"
             f"Customer: {E(st['customer']['persona'])}<br>Reason for the call: {E(st['customer_reason_for_call'])}<br>"
             f"Legitimate outcomes: {E(', '.join(x['outcome'] for x in st['legitimate_outcomes']))}</div>")
    for c in s["calls"]:
        o.append(f"<div class=call><h3>{E(c['code'])}</h3>")
        for line in c["spoken_conversation"]:
            who, _, txt = line.partition(": ")
            cut = txt.endswith(" —")
            txt = E(txt[:-2] if cut else txt).replace("\n", "<br>")
            o.append(f"<div class='turn {'c' if who == 'Customer' else 'a'}'><span class=who>{E(who)}</span><span>{txt}{' <span class=dash>— (cut off)</span>' if cut else ''}</span></div>")
        o.append("<details><summary>Readable trace (recognition, cut-off text, tools, runtime events)</summary><pre>"
                 + E("\n".join(c["readable_trace"])) + "</pre></details></div>")
o.append("</main>")
out.write_text("".join(o), encoding="utf-8"); print(out, out.stat().st_size)
