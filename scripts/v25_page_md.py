"""v25_page_md: everything on a call-log page (calls.json + blind.json) as one markdown file. Usage: v25_page_md.py <page_dir> <title>"""
import json, sys
P, TITLE = sys.argv[1], sys.argv[2]
d = json.load(open(P + "/calls.json")); B = json.load(open(P + "/blind.json")); s = d["summary"]; J = lambda x: json.dumps(x, ensure_ascii=False)
lab = lambda w: {"new": "this batch", "old": "group1-b2"}.get(w, w)
L = [f"# {TITLE}", "", "## Summary", "", f"- Calls: {s['calls']} · accepted: {s['accepted']} · spend ₹{s['spend_inr']} all-in · ₹ per accepted {s['inr_per_accepted']}",
     f"- Items in accepted calls: {s['items']} (validated tier: {s['validated']})", "", "| Sub-axis | Tier | Items | Target |", "|---|---|---|---|"]
L += [f"| {c['s']} | {c['tier']} | {c['n']} | {c['target'] if c['target'] is not None else '—'} |" for c in s["coverage"]]
L += ["", "## Blind check (judge Gemini 4 Neon, MEDIUM; each pair judged twice in swapped order)", "", "| New call | group1-b2 call | Verdict 1 | Verdict 2 | Counted as | Reason |", "|---|---|---|---|---|---|"]
L += [f"| {r['new']} | {r['old']} | {lab(r['verdict_1'])} | {lab(r['verdict_2'])} | {lab(r['winner']) if r['stable'] else 'unstable, excluded'} | {r['reason']} |" for r in B]
L += ["", "## Calls"]
for c in d["calls"]:
    L += ["", f"### {c['id']} · {c['lang']} · {c['dir']} · {c['arch']} · {c['stratum']}", "", f"- **Result:** {'ACCEPTED' if c['accepted'] else 'REJECTED'}",
          f"- **Agent:** {c['agent']} · **Customer:** {c['persona']} · situation kind: {c['situation_kind']}", f"- **Circumstance:** {c['circumstance']}",
          "- **Plants:** " + ("; ".join(f"{p['c']} → {p['s']} (caller turn {p['turn']})" for p in c["plants"]) or "none")]
    if c["dropped_plants"]: L.append("- **Dropped plants:** " + ", ".join(c["dropped_plants"]))
    if c["gates"]: L += ["- **Gate failures:**"] + [f"  - {g['gate']} ({g['rule']}): {g['reason']}" for g in c["gates"]]
    if c["items"]: L.append(f"- **Items ({len(c['items'])}):** " + ", ".join(c["items"]))
    if c["first_draft_issues"]: L += ["- **First-draft issues:**"] + [f"  - turn {k}: {'; '.join(v)}" for k, v in c["first_draft_issues"].items()]
    if c["repairs"]: L += ["- **Repairs:**"] + [f"  - repair {i + 1}, turns {r['turns']}: " + " | ".join(f"{k}: {'; '.join(v)}" for k, v in r["reasons"].items()) for i, r in enumerate(c["repairs"])]
    L += ["", "**Transcript**", ""]
    for t in c["turns"]:
        ex = []
        if t.get("items"): ex.append("items: " + ", ".join(i["sub_axis"] for i in t["items"]))
        if t.get("gates"): ex.append("gates: " + "; ".join(g if isinstance(g, str) else J(g) for g in t["gates"]))
        x = (" — *" + " · ".join(ex) + "*") if ex else ""
        if t["k"] == "agent": L.append(f"- **[{t['id']}] AGENT:** {t.get('text', '')}{x}")
        elif t["k"] == "caller":
            h = t.get("heard"); L.append(f"- **[{t['id']}] CUSTOMER:** {t.get('said') or '(silence)'}" + (f" (heard: {h})" if h and h != t.get("said") else "") + x)
        elif t["k"] == "tool": L.append(f"- *[{t['id']}] TOOL {t.get('name')}({J(t.get('args'))}) → {'ERROR' if t.get('error') else 'OK'}: {J(t.get('out'))[:600]}*{x}")
open(P + "/CALLS_FULL.md", "w").write("\n".join(L) + "\n"); print(len("\n".join(L)), "chars")
