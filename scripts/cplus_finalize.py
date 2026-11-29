"""Export traces, witnesses, scorecards; write RESULTS/COVERAGE/REVIEW_PACK/KEY. No API calls.
Usage: cplus_finalize.py <batch dir> <report dir>"""
import collections, json, os, random, re, statistics as st, sys
from pathlib import Path

from zen.providers.costs import aggregate, rows
from zen.qa import axes as AX, trace_conformance as TC
from zen.qa.trace_export import build, render
from zen.registries.domain import load_scenarios, load_tools
from zen.schemas.trace import Trace
from zen.simulation.situation import build as world_build, load, situations_dir
from zen.validation.validators import validate_trace

B, R = Path(sys.argv[1]), Path(sys.argv[2]); R.mkdir(parents=True, exist_ok=True); (R / "traces").mkdir(exist_ok=True)
plan = {c["id"]: c for c in json.loads((B / "situations.json").read_text())["chosen"] if c.get("id")}
SD, TOOLS, REG = load_scenarios("automotive"), load_tools("automotive"), AX.registry()
C = []
for d in sorted((B / "calls").iterdir()):
    f = next(d.glob("*__C__a1.json")); rec = json.loads(f.read_text()); sid, arm = d.name.split("__"); sit = load(situations_dir() / f"{sid}.yaml")
    ds = json.loads(next((d / "downstream").glob("*downstream.json")).read_text()); t = Trace.model_validate(rec["trace"])
    errs = sorted({e.code for e in validate_trace(t, world_build(sit)).errors})
    q = d / "downstream/qualified_checkpoints.jsonl"; items = [json.loads(l) for l in q.read_text().splitlines()] if q.exists() else []
    byk = {(p["boundary_event_id"], p["sub_axis_id"]): p for p in ds["hardened"].get("verified", [])}
    qual = {}
    for c in items:
        p = byk.get((c["boundary_event_id"], c["hidden"]["applicable_sub_axis_ids"][0]), {})
        qual[c["checkpoint_id"]] = {"acceptable": [p.get("required")] + list(p.get("acceptable_alternatives") or []) if p else None, "forbidden": p.get("prohibited"), "required": p.get("required"), "decision": p.get("decision")}
    led = [{"stage": k[0], "profile": k[1], "requests": v["requests"], "usd": v["usd"], "inr": v["inr"], "cached_tokens": v["cached_tokens"], "input_tokens": v["input_tokens"], "output_tokens": v["output_tokens"], "reasoning_tokens": v["reasoning_tokens"]}
           for k, v in aggregate(rows(d), "stage", "profile").items()]
    sdm = sit.model_dump(); tr = build(rec, sdm, {"customer": "gemini-3.7-flash" if arm == "F" else "claude-sonnet-anthropic", "agent": "claude-sonnet-anthropic", "notes": rec["notes"]}, items, qual, led)
    conf = TC.check(tr, errs, TC.hidden_strings(sdm), "final"); sd = SD[t.scenario_id]
    app = {s: AX.applicable(s, sd, t.agent_system_prompt, TOOLS) for s in REG}
    w = AX.witness(tr, rec, plan[sid]["targets"], app); cps = AX.checkpoints(w, [{"id": c["checkpoint_id"], "boundary": c["boundary_event_id"], "sub_axes": c["hidden"]["applicable_sub_axis_ids"]} for c in items], rec["trace"]["events"])
    sc = AX.scorecard(tr, rec, w, cps, errs)
    o = R / "traces" / d.name; o.mkdir(exist_ok=True)
    (o / "trace.json").write_text(json.dumps(tr, ensure_ascii=False, indent=1, default=str)); (o / "trace.md").write_text(render(tr)); (o / "scorecard.json").write_text(json.dumps({**sc, "witness": w, "applicability": app}, ensure_ascii=False, indent=1))
    C.append(dict(name=d.name, sid=sid, arm=arm, pkg=t.scenario_id, rec=rec, tr=tr, ds=ds, errs=errs, conf=conf, w=w, sc=sc, items=items, qual=qual, led=led, dir=sd.direction, targets=plan[sid]["targets"], app=app))

inr = lambda c: sum(x["inr"] for x in c["led"]); SITU = 23.8 / 10
arm = lambda a: [c for c in C if c["arm"] == a]
def words(c, who):
    return [len((x["clean"] if who == "customer" else x["say"]).split()) for x in c["tr"]["turns"] if x["who"] == who]
def real(cs):
    cu = [n for c in cs for n in words(c, "customer")]; ag = [n for c in cs for n in words(c, "agent")]; T = [x for c in cs for x in c["tr"]["turns"]]
    lin = [s for x in T if x["who"] == "customer" for s in x["llm_in"]]; num = [s for s in lin if re.search(r"\d", s)]
    say = [x["say"] for x in T if x["who"] == "agent"]
    return dict(cust=st.median(cu), le3=sum(n <= 3 for n in cu) / len(cu), agent=st.median(ag), p95=sorted(ag)[int(.95 * len(ag))], q=sum(s.replace("<end_call/>", "").rstrip().endswith("?") for s in say) / len(say),
                latin=sum(not re.search("[ऀ-ॿ]", s) for s in lin) / len(lin), digit_turns=len(num), turns=len(cu))
out = ["# C+ acceptance batch: results", "", "10 calls, 5 matched situations, channel=text, one attempt per call. Pairs share a situation, so there are 5 independent families. Costs are ledger values, not invoices.", ""]
out += ["## Cost", "", "| | ₹ per call at ₹100 | at ₹93.51 |", "|---|---|---|"]
for n, cs in (("All 10", C), ("Flash customer", arm("F")), ("Sonnet customer", arm("S"))):
    m = st.mean(inr(c) for c in cs) + SITU; out.append(f"| {n} (incl. ₹{SITU:.1f} situations, failed attempts included) | {m:.1f} | {m * .9351:.1f} |")
ok = [c for c in C if c["items"]]; tot = sum(inr(c) for c in C) + 10 * SITU; it = sum(len(c["items"]) for c in C)
out += ["", f"**Against ₹25:** missed. Per call with exported items ₹{tot / max(1, len(ok)):.1f}; per exported item ₹{tot / max(1, it):.1f}. Channel cost: ₹0 (text channel; audio not supported).", "",
        "| Stage | Profile | Requests | ₹ / call | Cached share | Reasoning share of output |", "|---|---|---|---|---|---|"]
for k, v in sorted(aggregate([r for c in C for r in rows(B / "calls" / c["name"])], "stage", "profile").items(), key=lambda x: -x[1]["usd"]):
    out.append(f"| {k[0]} | {k[1]} | {v['requests']} | {v['inr'] / 10:.2f} | {v['cached_tokens'] / max(1, v['input_tokens']):.0%} | {v['reasoning_tokens'] / max(1, v['output_tokens']):.0%} |")
out += ["", "## Funnel", "", "| Call | Package | Designed | Witnessed of designed | Proposed | Verified | Exported | Losses |", "|---|---|---|---|---|---|---|---|"]
for c in C:
    h, dd = c["ds"]["hardened"], c["ds"].get("discovery") or {}
    loss = [f"gate: {', '.join(c['ds']['source_gate']['reasons'])}"] if not c["ds"]["source_gate"]["eligible"] else []
    loss += [f"{n}× {k}" for k, n in collections.Counter(("verification: " + str(p.get("problems", ["?"])[0])[:60]) for p in dd.get("rejected_by_verification") or []).items()]
    loss += [f"{n}× {k}" for k, n in collections.Counter(r["status"] for r in h.get("rejected_by_mutation", [])).items()]
    out.append(f"| {c['name']} | {c['pkg']} | {len(c['targets'])} | {sum(c['w'][s]['status'] == 'witnessed' for s in c['targets'])} | {len(dd.get('proposed') or [])} | {len(dd.get('verified') or [])} | {len(c['items'])} | {'; '.join(loss) or '-'} |")
out += ["", "## Integrity", "", f"- Validator errors: {sum(bool(c['errs']) for c in C)} of 10 calls", f"- Source gate passed: {sum(c['ds']['source_gate']['eligible'] for c in C)} of 10",
        f"- Final conformance problems: {json.dumps({c['name']: c['conf'] for c in C if c['conf']}, ensure_ascii=False)}", f"- Unbacked claims: {sum('unbacked' in ' '.join(c['errs']) for c in C)}; hidden material in llm_in: {sum('hidden_material' in p for c in C for p in c['conf'])}",
        f"- Truncated responses (finish=length): {sum(r.get('finish') in ('length', 'max_tokens') for c in C for r in rows(B / 'calls' / c['name']))}",
        f"- Tool calls with a matching receipt: {sum(bool(x.get('receipt_id')) for c in C for x in c['tr']['turns'] if x['who'] == 'tool')} of {sum(x['who'] == 'tool' for c in C for x in c['tr']['turns'])}"]
out += ["", "## Realism (measured; not a human judgment)", "", "| | Customer median | ≤3 words | Agent median | Agent p95 | Agent ends in ? | Latin llm_in | Digit turns |", "|---|---|---|---|---|---|---|---|", "| Automotive cohort | 7 | 26% | 18 | - | - | 99% | - |"]
for n, cs in (("Flash customer", arm("F")), ("Sonnet customer", arm("S")), ("All", C)):
    r = real(cs); out.append(f"| {n} | {r['cust']} | {r['le3']:.0%} | {r['agent']} | {r['p95']} | {r['q']:.0%} | {r['latin']:.0%} | {r['digit_turns']} of {r['turns']} |")
J = B.parent / "cplus-judge-20261124/JUDGE_AGREEMENT.json"
out += ["", "## Judge agreement", ""]
if J.exists():
    j = json.loads(J.read_text()); out += [f"{j['agree_judge_answers']} of {j['answers_needing_judge']} answers that need the judge agree ({j['agree_judge_answers'] / max(1, j['answers_needing_judge']):.0%}), on {j['items']} items. Stopped early: {j['stopped'] or 'no'}. Caveat: {j['bias']}.", "", "Disagreements: " + (json.dumps(j["disagreements"], ensure_ascii=False) if j["disagreements"] else "none")]
else:
    out.append("Not available.")
out += ["", "## Possible over-strict checks to review", "", "- BOOKING-CANCEL situation synthesis failed twice: identity_mismatch (persona never uses the account holder's name).", "- Disclosure/volunteering rule in customer-single (keyword slots) causes most customer retries."]
(R / "RESULTS.md").write_text("\n".join(out))
# coverage
cov = ["# Coverage", "", "Text channel: every fault is designed (uncalibrated). Sources real_component and fault_bank: 0.", "", "| Fault / dynamic | Realised | Source |", "|---|---|---|"]
fc = collections.Counter((x["id"], x["source"]) for c in C for x in c["tr"]["realised"]["faults"] + c["tr"]["realised"]["dynamics"])
for i in [f"F{n}" for n in range(1, 20)] + [f"D{n}" for n in range(1, 8)]:
    k = {s: n for (a, s), n in fc.items() if a == i}; cov.append(f"| {i} | {sum(k.values())} | {k or '-'} |")
acts = collections.Counter(a for c in C for a, n in c["tr"]["realised"]["caller_acts"].items() for _ in range(n))
cov += ["", f"Caller acts taken: {dict(acts.most_common())}", f"Background-noise rate: 0 (not supported on text). Agent turns with a TTS-profile violation: {sum(bool(x.get('tts_findings')) for c in C for x in c['tr']['turns'] if x['who'] == 'agent')} of {sum(x['who'] == 'agent' for c in C for x in c['tr']['turns'])}. Conformance failures: {sum(bool(c['conf']) for c in C)} of 10.", "",
        "**Witness quality caveat:** keyword-based detectors have misses and false hits. Split by direction below; all calls are Hindi, all automotive.", "", "## Sub-axes (calls; items; families)", "", "| Sub-axis | Name | Critical | Planned | Witnessed (in / out) | Items | Families | Status |", "|---|---|---|---|---|---|---|---|"]
for s, r in REG.items():
    pl = sum(s in c["targets"] for c in C); wi = {x: sum(c["w"][s]["status"] == "witnessed" for c in C if c["dir"] == x) for x in ("inbound", "outbound")}
    its = [(c, i) for c in C for i in c["items"] if s in i["hidden"]["applicable_sub_axis_ids"]]; fam = {c["sid"] for c, _ in its}
    cov.append(f"| {s} | {r['name']} | {'yes' if r['critical'] else ''} | {pl} | {wi['inbound']} / {wi['outbound']} | {len(its)} | {len(fam)} | {'N/A' if s == 'A10.S01' else 'measured' if len(its) >= 45 and len(fam) >= 12 else 'preview'} |")
done = collections.Counter(s for c in C for i in c["items"] for s in i["hidden"]["applicable_sub_axis_ids"])
cov += ["", "## Planner picks for the next batch (deficit order)", ""]
cum = dict(done)
for k in sorted({c["pkg"] for c in C}):
    pool = [s for s in REG if AX.applicable(s, SD[k], "language format <end_call/>", TOOLS)[0]]; p = AX.plan(pool, cum, 3, k)
    for s in p:
        cum[s] = cum.get(s, 0) + 1
    cov.append(f"- {k}: {', '.join(p)}")
cov += ["", "## Scorecards (reference agent)", "", "| Call | Result | Critical unscored | Witnessed |", "|---|---|---|---|"] + [f"| {c['name']} | {c['sc']['call_result']} | {c['sc']['critical_unscored']} | {len(c['sc']['witnessed'])} |" for c in C]
(R / "COVERAGE.md").write_text("\n".join(cov))
# blind pack
rng = random.Random(20261124); order = C[:]; rng.shuffle(order); L = {c["name"]: f"Call {chr(65 + i)}" for i, c in enumerate(order)}
pk = ["# Review pack (blinded)", "", "Synthetic calls, text channel. CLEAN = what the caller said; LLM_IN = what the agent received. Model names and ids are in KEY.md; please rate before opening it.", ""]
for c in order:
    pk += [f"## {L[c['name']]}", "", render(c["tr"], reveal=False), f"Scorecard: **{c['sc']['call_result']}** ({len(c['sc']['witnessed'])} sub-axes witnessed)", ""]
allit = [(c, i) for c in C for i in c["items"]]; samp = rng.sample(allit, min(20, len(allit))); pk += ["# Items (20 sampled at random)", ""]
pool_txt = lambda i: i["candidate_input"]["messages"]
for n, (c, i) in enumerate(samp, 1):
    q = c["qual"][i["checkpoint_id"]]; h = i["hidden"]; pk += [f"## Item {n}", "", "Candidate-visible conversation (system prompt and tools omitted here):", "```text"]
    pk += [f"{m['role']}: {m.get('content') or ''}" + (f" ⟶ {[(t['name'], t.get('arguments')) for t in m['tool_calls']]}" if m.get("tool_calls") else "") for m in pool_txt(i)]
    pk += ["```", f"- **Capability:** {h['applicable_sub_axis_ids'][0]} {REG[h['applicable_sub_axis_ids'][0]]['name']}", f"- **Required:** {q.get('required')}", f"- **Acceptable alternatives:** {q.get('acceptable')}", f"- **Forbidden:** {q.get('forbidden')}",
           f"- **Reference answer:** {[e.get('raw_text') or {e.get('tool_name'): e.get('arguments')} for e in h['reference_continuation'] if e.get('type') in ('agent_generated', 'tool_call')]}", ""]
pk += ["# Rating sheet", "", "| Call | Customer naturalness (1–5) | Sounds like our production calls (1–5) | Causal coherence (1–5) | Consequential errors (y/n) | Comment |", "|---|---|---|---|---|---|"] + [f"| {L[c['name']]} | | | | | |" for c in order]
pk += ["", "| Item | Valid as a test (y/n) | Correct-answer set right (y/n) | Comment |", "|---|---|---|---|"] + [f"| {n} | | | |" for n in range(1, len(samp) + 1)]
(R / "REVIEW_PACK.md").write_text("\n".join(pk))
(R / "KEY.md").write_text("# Unblinding key (open after rating)\n\n" + "\n".join(f"- {L[c['name']]}: {c['name']} ({'Gemini Flash' if c['arm'] == 'F' else 'Sonnet'} customer, {c['pkg']}), {inr(c):.1f} ₹" for c in order) + "\n\n" + "\n".join(f"- Item {n}: {i['checkpoint_id']} from {c['name']}" for n, (c, i) in enumerate(samp, 1)))
print("items", it, "calls", len(C), "rendered")
