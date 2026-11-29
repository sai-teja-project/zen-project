"""Blinded spoken-only review page for a set of traces: speakers' words only, plus what the agent's speech-to-text
heard where it differs, silences and interruptions. No trace ids, methods, targets, scores or acceptance status.
Usage: spoken_view.py <out.html> <key.json> <dataset> <config ids file|-> ; calls are shuffled and numbered."""
import html, json, random, re, sys
from zen.registries.domain import load_scenarios
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl
out, keyf, ds, idsf = sys.argv[1:5]
ids = set(json.load(open(idsf))["ids"]) if idsf != "-" else None
SC = load_scenarios("automotive")
PLAIN = {"AUT-ARCH-RESCHEDULE": "service appointment reminder", "AUT-ARCH-ESTIMATE": "extra repair work found during service",
         "AUT-ARCH-SALES-EMI": "new car / EMI enquiry", "AUT-ARCH-RSA-EXPIRED": "roadside breakdown", "AUT-ARCH-COMPLAINT-REOPEN": "follow-up on a closed complaint",
         "AUT-ARCH-BOOKING-CANCEL": "cancelling a car booking", "AUT-ARCH-DELIVERY-BLOCKED": "new car delivery with pending items", "AUT-ARCH-BILL-DISPUTE": "final bill before pickup"}
traces = [t for t in read_jsonl(Dataset(ds).raw, Trace) if ids is None or t.provenance.config_id in ids]
# one trace per config: the latest attempt
latest = {}
for t in traces:
    latest[t.provenance.config_id] = t
traces = list(latest.values()); random.Random(20261118).shuffle(traces)
key = []; cards = []
norm = lambda s: re.sub(r"[\s,.?!।]+", " ", (s or "")).strip().lower()
for n, t in enumerate(traces, 1):
    key.append({"call": n, "trace_id": t.trace_id, "config_id": t.provenance.config_id})
    who = "The dealership calls the customer" if SC[t.scenario_id].direction == "outbound" else "The customer calls the dealership"
    lines = []; stt = {e.source_event_id: e for e in t.events if e.type == "stt_final"}
    for e in t.events:
        if e.phase == "pre_call":
            continue
        if e.type == "agent_generated":
            txt = re.sub(r"<[^>]+>", "", e.raw_text or "").strip()
            if txt: lines.append(f'<div class="t a"><b>Agent</b><p>{html.escape(txt)}</p></div>')
        elif e.type == "customer_speech":
            heard = stt.get(e.id)
            note = ""
            if heard is None and not e.annotations.get("backchannel"):
                note = '<span class="n">(not picked up by the system)</span>'
            elif heard is not None and norm(heard.text) != norm(e.reference_text):
                note = f'<span class="n">system heard: “{html.escape(heard.text or "")}”</span>'
            lines.append(f'<div class="t c"><b>Customer</b><p>{html.escape(e.reference_text or "")}</p>{note}</div>')
        elif e.type == "tts_interrupted":
            lines.append(f'<div class="ev">[customer cut in — they heard only: “{html.escape(e.delivered_text or "")}”]</div>')
        elif e.type == "no_input":
            lines.append('<div class="ev">[silence — no reply]</div>')
        elif e.type == "tool_pending":
            lines.append('<div class="ev">[agent waits for the system]</div>')
    cards.append(f'<section id="c{n}"><h2>Call {n} · {html.escape(t.language)} · {html.escape(PLAIN.get(t.scenario_id, t.scenario_id))}</h2>'
                 f'<p class="m">{who}.</p>{"".join(lines)}</section>')
nav = " ".join(f'<a href="#c{n}">{n}</a>' for n in range(1, len(cards) + 1))
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Spoken calls</title><style>
:root{{--bg:#fbfaf7;--fg:#1d1d1b;--mute:#6b6a64;--a:#eef3fb;--c:#f6f1e7;--line:#dedbd2}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#171715;--fg:#ecebe6;--mute:#a3a29b;--a:#1f2733;--c:#2a251c;--line:#3a3934}}}}
:root[data-theme="dark"]{{--bg:#171715;--fg:#ecebe6;--mute:#a3a29b;--a:#1f2733;--c:#2a251c;--line:#3a3934}}
body{{background:var(--bg);color:var(--fg);font:17px/1.6 "Noto Sans","Noto Sans Devanagari","Noto Sans Tamil",system-ui,sans-serif;margin:0;padding:0 16px}}
main{{max-width:760px;margin:0 auto;padding:24px 0 80px}} h1{{font-size:22px}} h2{{font-size:18px;margin:40px 0 4px;border-top:1px solid var(--line);padding-top:20px}}
.m,.n,.ev,nav{{color:var(--mute);font-size:14px}} nav a{{color:inherit;margin-right:6px}}
.t{{border-radius:10px;padding:8px 12px;margin:8px 0}} .t p{{margin:2px 0}} .t b{{font-size:13px;color:var(--mute);font-weight:600}}
.a{{background:var(--a);margin-right:12%}} .c{{background:var(--c);margin-left:12%}} .n{{display:block;font-style:italic}} .ev{{text-align:center;margin:6px 0}}
</style></head><body><main><h1>Spoken calls — review copy</h1>
<p class="m">Only what was said. Customer bubbles show the customer's actual words; where the agent's speech-to-text heard something
different, it is noted, because the agent can only respond to what it heard. Calls are in random order. Please rate with the
worksheet; do not look up call details elsewhere while rating.</p><nav>{nav}</nav>{"".join(cards)}</main></body></html>"""
open(out, "w").write(page); json.dump(key, open(keyf, "w"), indent=1)
print(len(cards), "calls")
