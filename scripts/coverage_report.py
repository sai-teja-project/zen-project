"""§3/§4 report: discovery outcomes (missed / invalid / redundant / valid) and the per-sub-axis coverage ladder
possible -> planned -> realized -> independently validated -> statistically sufficient.

Inputs: applicability_matrix.csv (scenario x sub-axis structural status), discovery/<dataset>.json (verified
opportunities), discovery-verify key + labels (independent check), pilot-v4 test_point_audit.csv (old points),
taxonomy, active rubrics, unsupported.yaml. Writes subaxis_coverage.csv and DISCOVERY_OUTCOMES.md.
"""
import collections, csv, json, re
from pathlib import Path
import yaml
from zen.generation.generator import extract_json
from zen.registries.taxonomy import load_taxonomy

D = Path("data/experiments/discovery")
import os
SETS = os.environ.get("ZEN_DISC_SETS", "exp5-B,exp5-C,pilot-v4.1,exp-v3,exp-v2").split(",")
SUFFICIENT = dict(instances=30, languages=4, families=8, precision=0.8)   # provisional, stated in the report

rub = yaml.safe_load(open("registries/evaluation/subaxis_rubrics/active_draft.yaml"))["rubrics"]
uns = yaml.safe_load(open("registries/evaluation/subaxis_rubrics/unsupported.yaml"))["rubrics"]
tax = {s.id: (a, s) for a in load_taxonomy().axes for s in a.sub_axes}
mat = list(csv.DictReader(open(D / "applicability_matrix.csv")))
st = collections.defaultdict(collections.Counter)
for r in mat:
    short = ("planned" if r["status"].startswith("planned") else "possible-not-realized" if r["status"].startswith("possible")
             else "realized" if r["status"] == "realized" else r["status"])
    st[r["sub_axis"].split()[0]][short] += 1
    st[r["sub_axis"].split()[0]]["_scen:" + r["scenario"] + ":" + short] += 1

recs = [x for s in SETS if (D / f"{s}.json").exists() for x in json.load(open(D / f"{s}.json"))]
real = collections.defaultdict(list)
prop = collections.defaultdict(list)
for x in recs:
    for v in x["proposed"]:
        prop[v["sub_axis_id"]].append(x["trace_id"])
for x in recs:
    for v in x["verified"]:
        real[v["sub_axis_id"]].append((x, v))

key = {k["id"]: k for k in json.load(open("data/handoff/discovery-verify/key.json"))}
lab = {}
for i in (1, 2):
    for l in extract_json(open(f"data/handoff/discovery-verify/VERIFY-{i}.response.json").read())["labels"]:
        lab[l["id"]] = l["label"]
val = collections.defaultdict(collections.Counter)
for i, l in lab.items():
    val[key[i]["sub_axis"]][l] += 1
prec_all = sum(l == "valid" for l in lab.values()) / len(lab)

# redundancy: same trace + same sub-axis + same deterministic-check signature at different boundaries
def sig(v):
    return json.dumps(sorted((a["type"], json.dumps(a.get("params") or {}, sort_keys=True, ensure_ascii=False))
                             for a in v["assertions"] if a["type"] != "semantic"), ensure_ascii=False)
red = 0; red_ex = []
for x in recs:
    seen = {}
    for v in x["verified"]:
        k = (v["sub_axis_id"], sig(v))
        if k in seen and sig(v) != "[]":
            red += 1; red_ex.append(f"{x['trace_id']} {v['sub_axis_id']} {seen[k]}≈{v['boundary_event_id']}")
        seen.setdefault(k, v["boundary_event_id"])

rows = []
for sid, (a, s) in sorted(tax.items()):
    R = real.get(sid, []); r0 = rub.get(sid, {})
    langs = {x["language"] for x, _ in R}; fams = {x["family"] for x, _ in R}
    modes = collections.Counter(x["mode"] for x, _ in R)
    v = val.get(sid, collections.Counter()); vn = sum(v.values())
    p = v["valid"] / vn if vn else None
    status = ("unsupported" if sid in uns else "no rubric" if sid not in rub else
              "statistically sufficient" if len(R) >= SUFFICIENT["instances"] and len(langs) >= SUFFICIENT["languages"]
              and len(fams) >= SUFFICIENT["families"] and (p or 0) >= SUFFICIENT["precision"] else
              "independently validated (sample)" if v["valid"] else "realized" if R else
              "planned" if st[sid].get("planned") else "possible" if st[sid].get("possible-not-realized") else "not observed")
    rows.append({
        "sub_axis": sid, "name": s.name, "axis": f"{a.id} {a.name}",
        "manifestations": len(s.variants), "manifestation_names": "; ".join(x.name for x in s.variants),
        "required_conditions": "; ".join(" + ".join(x) if isinstance(x, list) else str(x) for x in (r0.get("triggers") or []) + (r0.get("applicability") or [])) or (uns.get(sid, {}).get("unsupported_reason", "")),
        "execution_scope": ",".join(r0.get("evaluation_scope") or []) or ("unsupported_frozen_checkpoint" if sid in uns else ""),
        "rubric": "unsupported" if sid in uns else ("active draft (" + r0.get("evaluation_method", "?") + ")" if sid in rub else "none"),
        "possible_scenarios": sum(n for k, n in st[sid].items() if k.startswith("_scen") and not k.endswith(("unsupported", "no rubric", "not observed"))),
        "planned_scenarios": st[sid].get("planned", 0),
        "realized_instances": len(R), "realized_naturalistic": modes["naturalistic"], "realized_diagnostic": modes["diagnostic"],
        "languages": len(langs), "families": len(fams),
        "proposed": len(prop.get(sid, [])),
        "trace_ids": " ".join(sorted({x["trace_id"] for x, _ in R})),
        "validated_trace_ids": " ".join(sorted({key[i]["trace"] for i, l in lab.items() if l == "valid" and key[i]["sub_axis"] == sid})),
        "example_evidence": (R[0][1].get("decision", "")[:160] + " | why: " + R[0][1].get("why_discriminative", "")[:160]) if R else "",
        "independent_sample": vn, "independent_valid": v["valid"], "native_validated": 0,
        "status": status,
    })
with open(D / "subaxis_coverage.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

# old declared vs discovered
audit = {(r["trace"], r["event"], r["sub_axis"].split()[0]): r["verdict"] for r in csv.DictReader(open("data/datasets/pilot-v4/test_point_audit.csv"))}
disc = {(x["trace_id"], v["boundary_event_id"], v["sub_axis_id"]) for x in recs for v in x["verified"]}
old_found = collections.Counter(); old_missed = collections.Counter()
for k, verdict in audit.items():
    (old_found if k in disc else old_missed)[verdict] += 1
tot_prop = sum(len(x["proposed"]) for x in recs); tot_ver = sum(len(x["verified"]) for x in recs)
cnt = collections.Counter(r["status"] for r in rows)
L = ["# Discovery outcomes and coverage ladder (2026-11-18)\n",
     f"Corpus: {len(recs)} accepted calls in {', '.join(SETS)}. Proposed {tot_prop}, passed deterministic verification {tot_ver}.\n",
     "## Opportunity outcomes",
     f"- **Genuinely valid (independent sample):** {sum(l=='valid' for l in lab.values())}/{len(lab)} = {prec_all:.0%}; "
     "projected ≈" + f"{round(tot_ver*prec_all)} of {tot_ver} (model reviewer, same family; not human).",
     f"- **Invalid:** {tot_prop - tot_ver} rejected by deterministic checks + an estimated {round(tot_ver*(1-prec_all))} that pass checks but are "
     "invalid (independent sample: checks too strict ×3, wrong sub-axis ×1).",
     f"- **Redundant:** {red} verified opportunities repeat the same sub-axis with the same deterministic checks at another boundary of the same call "
     f"(kept once in counts below would lower realized instances by {red}). Examples: " + "; ".join(red_ex[:5]),
     f"- **Previously declared (v4 audit, 28 points) vs discovery:** rediscovered {sum(old_found.values())} {dict(old_found)}; "
     f"not rediscovered {sum(old_missed.values())} {dict(old_missed)}. Of those, {old_missed['valid'] + old_missed['valid_with_label_change']} were valid "
     "points discovery failed to find (a real recall gap: the reviewer is told most points test 0-1 sub-axes and is conservative); the rest were "
     "already judged invalid, redundant or in need of revision. Recall cannot be measured properly without a human-labelled set.",
     "- **Previously missed:** 143 discovered opportunities had never been declared by the authors (see COMPARISON.md).\n",
     "## Coverage ladder per sub-axis (`subaxis_coverage.csv`)",
     f"Statistical sufficiency (provisional definition): ≥{SUFFICIENT['instances']} verified instances, ≥{SUFFICIENT['languages']} languages, "
     f"≥{SUFFICIENT['families']} families, sample precision ≥{SUFFICIENT['precision']}. Native validation: 0 everywhere.\n",
     "| status | sub-axes |", "|---|---|"] + [f"| {k} | {v} |" for k, v in cnt.most_common()] + ["",
     "| sub-axis | status | proposed | verified (nat/diag) | langs | families | indep. valid/sample | manifestations | scope |", "|---|---|---|---|---|---|---|---|---|"] + [
     f"| {r['sub_axis']} {r['name']} | {r['status']} | {r['proposed']} | {r['realized_instances']} ({r['realized_naturalistic']}/{r['realized_diagnostic']}) | {r['languages']} | {r['families']} | {r['independent_valid']}/{r['independent_sample']} | {r['manifestations']} | {r['execution_scope']} |" for r in rows] + [
     "", "## Per sub-axis: traces, conditions and an applicability example", ""] + [
     f"**{r['sub_axis']} {r['name']}** ({r['status']}). Conditions: {r['required_conditions'] or '—'}. Manifestations: {r['manifestation_names']}.  \n"
     f"Verified in: {r['trace_ids'] or 'none'}.  \nIndependently judged valid in: {r['validated_trace_ids'] or 'none'}.  \n"
     f"Example: {r['example_evidence'] or '—'}\n" for r in rows]
open(D / "DISCOVERY_OUTCOMES.md", "w").write("\n".join(L) + "\n")
print("\n".join(L[:14])); print(cnt)
