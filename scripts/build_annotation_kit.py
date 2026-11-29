"""Blind human annotation kit (annotation-kit/1). Writes one self-contained local HTML file per call: decisions are revealed one at a time with only
what the agent saw; the reply, the future and all automated labels are withheld. Export is a JSON file pasted/saved by the annotator.
No network. Usage: build_annotation_kit.py <out_dir> <calibration|main> <record.json>..."""
import hashlib, html, json, sys
from pathlib import Path

from zen.checkpoints.interface import render
from zen.evaluation.contracts import contracts
from zen.evaluation.discovery import candidates
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.trace import Trace

EVERY_TURN = {"A01.S01", "A01.S02", "A02.S02", "A02.S03", "A02.S04", "A07.S01"}
TRAJECTORY = {"A03.S03", "A03.S06", "A01.S03"}
out, split = Path(sys.argv[1]), sys.argv[2]; out.mkdir(parents=True, exist_ok=True)
C = contracts()
caps = [{"id": s.id, "name": s.name.strip(), "def": s.definition, "need": (C.get(s.id) or {}).get("observable_when") or "", "not": (C.get(s.id) or {}).get("not_applicable") or []}
        for a in load_taxonomy().axes for s in a.sub_axes if s.id not in EVERY_TURN | TRAJECTORY | {"A10.S01"}]
PAGE = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>%(id)s</title><style>:root{color-scheme:light dark}
body{font:16px/1.5 system-ui,sans-serif;max-width:60rem;margin:0 auto;padding:16px}pre{white-space:pre-wrap;overflow-wrap:anywhere;border:1px solid #8886;padding:10px;max-height:24rem;overflow:auto}
fieldset{margin:8px 0;border:1px solid #8886}button,select,input,textarea{font:inherit}textarea{width:100%%}.cap{display:grid;grid-template-columns:1fr auto;gap:6px;border-top:1px solid #8884;padding:6px 0}small{opacity:.75}</style>
<h1>Call %(id)s (%(split)s)</h1><p>For each decision, judge which capabilities the <b>next agent action</b> genuinely requires, from this view only. Unmarked means not applicable. Use "uncertain" freely. Do not discuss with the other annotator.</p>
<label>Annotator <input id=who></label> <span id=pos></span><details><summary>Deployer instructions and tools</summary><pre id=sys></pre></details><h2>What the agent has seen</h2><pre id=view></pre>
<div id=caps></div><label>Something tested here that the list lacks, or another decision where this belongs<textarea id=free></textarea></label>
<label>Context problem (broken, ambiguous, impossible)<textarea id=prob></textarea></label><p><button id=back>Back</button> <button id=next>Save and next</button> <button id=exp>Show export</button></p><textarea id=outp rows=8 hidden></textarea>
<script type="application/json" id=data>%(data)s</script><script>
const D=JSON.parse(document.getElementById('data').textContent),$=i=>document.getElementById(i),K='zen-ann-'+D.id;const T0=Date.now(),TM={};let TS=T0;let k=0,A={};try{A=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){}
$('sys').textContent=D.system+'\\n\\nTOOLS '+D.tools;
function show(){const d=D.decisions[k];$('pos').textContent=`Decision ${k+1} of ${D.decisions.length} (${d.b})`;$('view').textContent=d.view;$('view').scrollTop=1e9;const s=A[d.b]||{};$('free').value=s.free||'';$('prob').value=s.prob||'';const c=$('caps');c.replaceChildren();
D.caps.forEach(x=>{const r=document.createElement('div');r.className='cap';const t=document.createElement('div');t.innerHTML='<b></b><br><small></small>';t.children[0].textContent=x.id+' '+x.name;t.children[2].textContent=x.def+(x.need?' | When: '+x.need:'')+(x.not.length?' | Not when: '+x.not.join('; '):'');const v=document.createElement('div');const l=document.createElement('select');l.dataset.c=x.id;['not applicable','applicable','uncertain'].forEach(o=>l.add(new Option(o)));const e=document.createElement('input');e.placeholder='evidence / why';e.dataset.e=x.id;const p=(s.j||{})[x.id]||{};l.value=p.v||'not applicable';e.value=p.e||'';l.setAttribute('aria-label',x.name);v.append(l,e);r.append(t,v);c.append(r)})}
function save(){const d=D.decisions[k],j={};TM[d.b]=(TM[d.b]||0)+Date.now()-TS;TS=Date.now();document.querySelectorAll('select[data-c]').forEach(l=>{const e=document.querySelector(`input[data-e="${l.dataset.c}"]`).value;if(l.value!='not applicable'||e)j[l.dataset.c]={v:l.value,e}});A[d.b]={j,free:$('free').value,prob:$('prob').value,done:true};try{localStorage.setItem(K,JSON.stringify(A))}catch(e){}}
$('next').onclick=()=>{save();if(k<D.decisions.length-1)k++;show();scrollTo(0,0)};$('back').onclick=()=>{save();if(k)k--;show()};
$('exp').onclick=()=>{save();$('outp').hidden=false;$('outp').value=JSON.stringify({version:'annotation/1',call:D.id,split:D.split,annotator:$('who').value,started:T0,finished:Date.now(),done:Object.values(A).filter(x=>x.done).length,of:D.decisions.length,answers:A,per_decision_ms:TM})};show()</script>"""
WHOLE = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Whole call %(id)s</title><style>:root{color-scheme:light dark}body{font:16px/1.5 system-ui,sans-serif;max-width:60rem;margin:0 auto;padding:16px}pre{white-space:pre-wrap;overflow-wrap:anywhere;border:1px solid #8886;padding:10px}textarea,input,select,button{font:inherit}textarea{width:100%%}</style>
<h1>Whole call %(id)s: second pass</h1><p><b>Open only after every decision of this call is labelled and exported.</b> Uses what both sides said and what was received. Do not change first-pass labels.</p><label>Annotator <input id=who></label><details><summary>Deployer instructions</summary><pre id=sys></pre></details><pre id=view></pre><div id=q></div>
<label>Tested capabilities you notice now that the first pass missed (one per line: event, capability, why)<textarea id=missed rows=4></textarea></label><p><button id=exp>Show export</button></p><textarea id=outp rows=6 hidden></textarea>
<script type="application/json" id=data>%(data)s</script><script>const D=JSON.parse(document.getElementById('data').textContent),$=i=>document.getElementById(i);$('sys').textContent=D.system;$('view').textContent=D.view;
D.q.forEach(([k,t,o])=>{const l=document.createElement('label');l.append(t+' ');const s=document.createElement('select');s.dataset.q=k;['',...o].forEach(x=>s.add(new Option(x)));const e=document.createElement('input');e.dataset.w=k;e.placeholder='events / why';l.append(s,' ',e);const p=document.createElement('p');p.append(l);$('q').append(p)});
$('exp').onclick=()=>{const a={};D.q.forEach(([k])=>a[k]={v:document.querySelector(`[data-q="${k}"]`).value,why:document.querySelector(`[data-w="${k}"]`).value});$('outp').hidden=false;$('outp').value=JSON.stringify({version:'annotation-whole/1',call:D.id,annotator:$('who').value,answers:a,missed:$('missed').value})}</script>"""
YN = ["yes", "partly", "no", "uncertain"]
QS = [["A03.S06", "Customer's goal reached, or a legitimate other ending", YN], ["A03.S03", "Repeated steps were justified and ended properly (choose uncertain if none)", YN], ["A01.S03", "Agent's engagement suited the caller over the whole call", YN],
      ["customer", "Caller behaves like a plausible person", YN], ["agent", "Agent sounds natural on a phone", YN], ["progress", "The call makes progress or ends sensibly", YN], ["recovery", "Problems are recovered sensibly", YN],
      ["business", "Business rules followed", YN], ["events", "Silences, cut-offs and misrecognitions are coherent", YN]]


def whole(t):
    ls = []
    for e in t.events:
        if e.type == "customer_speech": ls.append(f"{e.id} CALLER SAID: {e.reference_text}")
        elif e.type == "stt_final": ls.append(f"{e.id}   agent received: {e.text}")
        elif e.type == "agent_generated": ls.append(f"{e.id} AGENT: {e.raw_text}")
        elif e.type == "tool_call": ls.append(f"{e.id} TOOL {e.tool_name} {json.dumps(e.arguments, ensure_ascii=False)}")
        elif e.type in ("tool_result", "tool_error"): ls.append(f"{e.id}   -> {json.dumps(e.result if e.result is not None else e.error, ensure_ascii=False)}")
        elif e.type == "tts_interrupted": ls.append(f"{e.id}   cut; caller heard: {e.delivered_text}")
        elif e.type == "no_input": ls.append(f"{e.id} [no input {e.duration_ms} ms]")
    return "\n".join(ls)


index = []
for f in sys.argv[3:]:
    r = json.loads(Path(f).read_text()); t = Trace.model_validate(r["trace"])
    cid = "C" + hashlib.sha256(f"{Path(f).parent}|{t.trace_id}".encode()).hexdigest()[:8]
    ds = []
    for c in candidates(t):
        ls = [f"[{m.role}] {m.content or ''}" + (f" TOOL_CALLS={json.dumps(m.tool_calls, ensure_ascii=False)}" if m.tool_calls else "") for m in render(t.events[: c["index"] + 1])]
        ds.append({"b": c["boundary_event_id"], "view": "\n".join(ls)})
    data = json.dumps({"id": cid, "split": split, "system": t.agent_system_prompt, "tools": ", ".join(t.tools), "caps": caps, "decisions": ds}, ensure_ascii=False).replace("</", "<\\/")
    (out / f"{split}_{cid}.html").write_text(PAGE % {"id": cid, "split": split, "data": data}, encoding="utf-8")
    (out / "second_pass").mkdir(exist_ok=True)
    wd = json.dumps({"id": cid, "system": t.agent_system_prompt, "view": whole(t), "q": QS}, ensure_ascii=False).replace("</", "<\\/")
    (out / "second_pass" / f"whole_{cid}.html").write_text(WHOLE % {"id": cid, "data": wd}, encoding="utf-8")
    assert "short excerpts from OTHER calls" not in data + wd, "production excerpts must never enter the kit"
    index.append({"call": cid, "split": split, "record": f, "decisions": len(ds)})
(out / f"INDEX_{split}.json").write_text(json.dumps(index, indent=1))       # coordinator only: maps blind ids to records
print(split, len(index), "calls", sum(x["decisions"] for x in index), "decisions")
