const D = JSON.parse(document.getElementById("zen-data").textContent);
const LN = {"hi-IN":"Hindi","ta-IN":"Tamil","te-IN":"Telugu","kn-IN":"Kannada","ml-IN":"Malayalam","mr-IN":"Marathi"};
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const short = s => s.replace("AUT-ARCH-","").replace(/-/g," ").toLowerCase().replace(/^\w/, c=>c.toUpperCase());
const S = D.summary;
document.getElementById("stats").innerHTML = [
  [S.v2.accepted + " / " + S.v2.calls, "v2 calls accepted"],
  [S.v2.checkpoints, "frozen checkpoints"],
  [S.v2.turns, "customer turns per call"],
  [(S.v2.observed.messy||0) + " · " + (S.v2.observed.moderate||0) + " · " + (S.v2.observed.simple||0), "messy · moderate · simple (observed)"],
  [S.taxonomy.scorable_sub_axes + " / " + S.taxonomy.sub_axes, "sub-axes with draft rubrics"],
  [S.v1_under_v2_rules.accepted + " / " + S.v1_under_v2_rules.of, "first-pilot calls passing new rules"],
].map(([b,s]) => `<div class="stat"><b>${esc(b)}</b><span>${esc(s)}</span></div>`).join("");

const GROUPS = ["v2 matched pilot","v2 regeneration","v1 original"];
let group = GROUPS[0], lang = "all", cur = null;
function chips(id, opts, val, label, set){
  document.getElementById(id).innerHTML = opts.map(o => `<button class="chip" id="${id}-${o.replace(/\W/g,'')}" aria-pressed="${o===val}" data-v="${esc(o)}">${esc(label(o))}</button>`).join("");
  document.querySelectorAll(`#${id} .chip`).forEach(b => b.onclick = () => { set(b.dataset.v); render(); });
}
function render(){
  chips("groups", GROUPS, group, g => g, v => group = v);
  chips("langs", ["all", ...Object.keys(LN)], lang, l => l==="all" ? "All languages" : LN[l], v => lang = v);
  const ts = D.traces.filter(t => t.group===group && (lang==="all" || t.lang===lang));
  if (!cur || !ts.includes(cur)) cur = ts[0];
  document.getElementById("tlist").innerHTML = ts.map(t => `<button class="titem" data-i="${D.traces.indexOf(t)}" aria-current="${t===cur}">
    <div class="row"><b>${esc(short(t.scenario))}</b><span class="tag">${esc(LN[t.lang])}</span></div>
    <div class="row muted"><span>observed ${esc(t.observed.level||"?")} · ${esc(t.terminal)}</span><span>${t.checkpoints.length} cp</span></div>
    ${t.v1_errors && t.v1_errors.length ? `<div class="row"><span class="tag fault">fails new rules</span></div>` : ""}</button>`).join("") || "<p class='muted'>No calls here.</p>";
  document.querySelectorAll(".titem").forEach(b => b.onclick = () => { cur = D.traces[+b.dataset.i]; render(); });
  detail(cur);
}
function hl(text, errs, key){
  let s = esc(text);
  (errs||[]).forEach(e => { const span = e[key]; if (span && span !== "...") s = s.split(esc(span)).join(`<mark>${esc(span)}</mark>`); });
  return s;
}
function sub(id, extra){
  const v = D.sub_axes[id] || {name:id, axis:""};
  return `<span class="v" title="${esc(v.axis)}"><span class="mono">${esc(id)}</span> ${esc(v.name)}${extra||""}</span>`;
}
function detail(t){
  const el = document.getElementById("detail");
  if (!t) { el.innerHTML = "<p>No calls for this selection.</p>"; return; }
  const ev = t.events, byId = Object.fromEntries(ev.map(e => [e.id, e]));
  const byB = {}; t.checkpoints.forEach(c => (byB[c.boundary] = byB[c.boundary] || []).push(c));
  const cut = Object.fromEntries(ev.filter(e => e.type==="tts_interrupted").map(e => [e.source_event_id, e]));
  const ph = t.observed.phenomena || {};
  let h = `<div style="display:grid;gap:6px"><h3>${esc(short(t.scenario))} <span class="tag">${esc(LN[t.lang])}</span> <span class="tag ok">${esc(t.terminal)}</span></h3>
    <p class="mono muted">${esc(t.id)} · ${esc(t.group)}${t.composite? " · composite "+esc(t.composite):""}</p></div>`;
  if (t.v1_errors && t.v1_errors.length) h += `<div class="errs"><b>Why this first-pilot call fails the corrected rules</b>${t.v1_errors.map(e => `<span>${esc(e)}</span>`).join("")}</div>`;
  const c = t.customer || {}, traits = c.traits || {};
  h += `<dl class="meta">
    <div><dt>Intended → observed complexity</dt><dd>${esc(t.intended)} → <b>${esc(t.observed.level)}</b> (${t.observed.customer_turns} customer turns)</dd></div>
    <div><dt>Observed phenomena</dt><dd>${esc(Object.entries(ph).map(([k,v])=>k.replace(/_/g," ")+" ×"+v).join(", ") || "none")}</dd></div>
    <div><dt>Customer</dt><dd>${esc([c.initial_emotion||c.emotional_state, c.time_pressure && "time pressure "+c.time_pressure, c.misconception && c.misconception!=="none" && c.misconception.replace(/_/g," "), c.needs_to_consult && c.needs_to_consult!=="none" && "consults "+c.needs_to_consult, traits.communication_style].filter(Boolean).join(" · "))}</dd></div>
    <div><dt>Environment · faults</dt><dd>${esc([t.environment.setting, t.environment.noise].filter(Boolean).join(" · "))} · ${t.faults.length? esc(t.faults.map(f=>f.tool+" → "+f.type).join("; ")) : "no faults"}</dd></div>
  </dl>
  <div class="legend"><span><i style="background:var(--cust)"></i>what the agent received</span><span><i style="background:var(--hidden)"></i>hidden from the agent</span><span><i style="background:var(--agent)"></i>agent</span><span><i style="background:var(--tool)"></i>tools</span><span><i style="background:var(--accent)"></i>checkpoint</span></div><div class="tl">`;
  ev.forEach(e => {
    let r = "";
    const pre = e.phase === "pre_call";
    switch (e.type) {
      case "call_started": r = `<div class="ev"><div class="lane">call</div><div class="sys">Call connected</div></div>`; break;
      case "call_ended": r = `<div class="ev"><div class="lane">call</div><div class="sys">Call ended</div></div>`; break;
      case "customer_speech":
        if ((e.annotations||{}).backchannel) r = `<div class="ev"><div class="lane">backchannel</div><div class="bc">“${esc(e.reference_text)}” while the agent talks (playback continues; not sent to the agent)</div></div>`;
        else if ((e.annotations||{}).hung_up) r = "";
        break;
      case "stt_final": {
        const src = byId[e.source_event_id] || {};
        const seg = e.segment != null ? ` <span class="mono">(segment ${e.segment+1})</span>` : "";
        r = `<div class="ev"><div class="lane">customer</div><div class="bub cust">${hl(e.text, e.stt_errors, "span_stt")}${seg}`;
        (e.stt_errors||[]).forEach(x => { r += `<div class="hid">${hl(src.reference_text, [x], "span_ref")} <span class="mono">· ${esc(x.type)}${x.recoverability? " · "+esc(x.recoverability):""}</span></div>`; });
        r += `</div></div>`; break; }
      case "customer_background_speech": r = `<div class="ev"><div class="lane">background</div><div class="sys">${esc(e.reference_text)} <span class="mono">(not sent to the agent)</span></div></div>`; break;
      case "agent_generated": {
        const k = cut[e.id];
        r = `<div class="ev"><div class="lane">agent</div><div class="bub agent">${k ? esc(k.delivered_text)+`<del>${esc(k.undelivered_text)}</del>` : esc(e.raw_text)}</div></div>`; break; }
      case "tts_interrupted": r = `<div class="ev"><div class="lane">barge-in</div><div class="sys">Caller cut in; the struck text above was never heard. The agent is told what was delivered.</div></div>`; break;
      case "tool_call": r = `<div class="ev"><div class="lane">${pre?"pre-call":"tool call"}</div><div class="bub ${pre?"pre":"tool"}">${esc(e.tool_name)}(${esc(JSON.stringify(e.arguments))})</div></div>`; break;
      case "tool_pending": r = `<div class="ev"><div class="lane">tool</div><div class="sys">${esc(e.tool_name)} still running after ${esc(e.duration_ms)} ms</div></div>`; break;
      case "tool_result": r = `<div class="ev"><div class="lane">${pre?"pre-call":"result"}</div><div class="bub ${pre?"pre":"tool"}">${esc(JSON.stringify(e.result))}</div></div>`; break;
      case "tool_error": r = `<div class="ev"><div class="lane">error</div><div class="bub tool" style="border-left-color:var(--hidden)">${esc(JSON.stringify(e.error))}</div></div>`; break;
      case "no_input": r = `<div class="ev"><div class="lane">silence</div><div class="sys">No input for ${Math.round((e.duration_ms||0)/1000)} s (sent to the agent as a no-input event)</div></div>`; break;
      case "customer_state_update": r = `<div class="ev"><div class="lane">state</div><div class="sys">${esc(Object.entries(e.annotations||{}).map(([k,v])=>k.replace(/_/g," ")+": "+v).join(" · "))} <span class="mono">(evaluator only)</span></div></div>`; break;
    }
    h += r;
    (byB[e.id]||[]).forEach(cp => {
      const res = cp.results || {};
      h += `<div class="cp"><h4>${cp.twin_of ? "Clean twin" : "Checkpoint"} · ${esc(cp.id)} · ${esc(cp.scope.replace("_"," "))} · ${cp.messages} messages${cp.pending.length? " · "+cp.pending.length+" pending tool op":""}</h4>
        <div class="vlist">${cp.applicable.map(s => sub(s, ["careful","eager"].map(m => res[m] && res[m][s] ? ` <span class="verd ${res[m][s]}" title="${m} mock">${m[0]}:${res[m][s]}</span>`:"").join(""))).join("")}</div>
        ${cp.applicable.map(s => `<div class="why"><b class="mono">${esc(s)}</b> ${esc((cp.rationale[s]||[]).join(" · "))}${(cp.manifestations[s]||[]).length ? " · form: "+esc(cp.manifestations[s].map(v => D.variant_names[v]||v).join(", ")) : ""}</div>`).join("")}
        ${Object.keys(cp.rejected).length ? `<div class="why">Proposed but not applicable: ${Object.entries(cp.rejected).map(([s,w]) => `<span class="mono">${esc(s)}</span> (${esc(w)})`).join("; ")}</div>` : ""}
        ${cp.assertions.length ? `<div class="muted">Hidden checks: ${esc(cp.assertions.map(a => a.type.replace(/_/g," ") + (a.desc? " — "+a.desc:"")).join("; "))}</div>` : ""}</div>`;
    });
  });
  el.innerHTML = h + "</div>";
}
function scores(){
  const R = S.reports, axes = Object.keys(R.careful.axes).sort();
  const cell = x => x==null ? "—" : `<div style="display:flex;gap:8px;align-items:center"><span style="width:3.2em">${x.toFixed(2)}</span><div class="bar"><span style="width:${x*100}%"></span></div></div>`;
  const cr = m => R[m].critical;
  document.getElementById("scores").innerHTML = `<thead><tr><th>Axis</th><th>Careful mock</th><th>Eager mock</th></tr></thead><tbody>
    ${axes.map(a => `<tr><td>${esc(a)} ${esc(R.careful.axis_names[a])}</td><td>${cell(R.careful.axes[a])}</td><td>${cell(R.eager.axes[a] ?? null)}</td></tr>`).join("")}
    <tr><td><b>Overall</b></td><td>${cell(R.careful.overall)}</td><td>${cell(R.eager.overall)}</td></tr>
    <tr><td>Critical sub-axis failures</td><td>${cr("careful").critical_failures} of ${cr("careful").critical_observations}</td><td>${cr("eager").critical_failures} of ${cr("eager").critical_observations}</td></tr></tbody>`;
}
document.getElementById("cmp").textContent = D.comparison;
render(); scores();
