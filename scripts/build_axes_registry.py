"""Owner coverage plan workbook -> configs/eval/axes_registry.yaml and axes_mapping.md. Usage: build_axes_registry.py <plan.xlsx> <owner axes.xlsx>"""
import re, sys, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

from zen.registries.taxonomy import load_taxonomy

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
z = zipfile.ZipFile(sys.argv[1])
ss = ["".join(t.text or "" for t in si.iter(NS + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))] if "xl/sharedStrings.xml" in z.namelist() else []


def cells(r):
    out = {}
    for c in r:
        v = c.find(NS + "v"); x = v.text if v is not None else "".join(q.text or "" for q in c.iter(NS + "t"))
        out[re.match(r"[A-Z]+", c.get("r") or "A").group(0)] = ss[int(x)] if c.get("t") == "s" and x else (x or "")
    return out


rows = [cells(r) for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row")][1:]
rows = [r for r in rows if re.match(r"\d+ ", r.get("A", "")) and r.get("B")]
tax = load_taxonomy(); old = [(s.id, s.name.strip(), a.id) for a in (tax.axes.values() if isinstance(tax.axes, dict) else tax.axes) for s in a.sub_axes]
by_axis = {}
for o in old:
    by_axis.setdefault(int(o[2][1:]), []).append(o)
words = lambda t: set(re.findall(r"[a-z]{4,}", t.lower()))
reg, used, log = {}, set(), []
CRIT = {"A03.S04", "A08.S02", "A05.S05", "A09.S01", "A04.S01"}
TRIG = {"always": "always_on", "stimulus": "stimulus", "spec": "spec_rule", "structure": "structure", "whole": "whole_call"}
for r in rows:
    ax = int(r["A"].split()[0]); pool = [o for o in by_axis.get(ax, []) if o[0] not in used]
    best = max(pool, key=lambda o: len(words(o[1]) & words(r["B"])) / max(1, len(words(o[1]) | words(r["B"]))), default=None)
    if best is None or (not words(best[1]) & words(r["B"]) and r["B"] != best[1]):
        log.append((r["B"], None)); continue
    used.add(best[0]); log.append((r["B"], best))
    tc = r.get("C", "").lower()
    reg[best[0]] = {"name": r["B"], "axis": r["A"], "trigger": [v for k, v in TRIG.items() if k in tc] or ["n/a"], "governors": r.get("D", ""), "witness_rule": r.get("E", ""),
                    "placement": r.get("F", ""), "oracle": r.get("G", ""), "critical": best[0] in CRIT, "critical_note": "only where an entity is committed" if best[0] == "A04.S01" else None,
                    "eval_minimum": {"items": 45, "families": 12}, "minimum_as_written": r.get("H", ""), "training_density": r.get("I", ""), "notes": r.get("J", "")}
# owner taxonomy: definitions (and variants as REFERENCE only) merged by axis number and name; differences are reported
from openpyxl import load_workbook
own, ax = [], None
for r in load_workbook(sys.argv[2], data_only=True).worksheets[0].iter_rows(values_only=True):
    m = re.match(r"\s*Axis\s*(\d+)", str(r[0] or ""))
    if m:
        ax = int(m.group(1)); continue
    if ax and r[1]:
        own.append((ax, str(r[1]).strip(), str(r[2] or "").strip(), str(r[3] or "").strip()))
sim = lambda a, b: len(words(a) & words(b)) / max(1, len(words(a) | words(b)))
left, olog = set(reg), []
for ax, name, defn, var in own:
    c = [k for k in left if int(k[1:3]) == ax]
    k = max(c, key=lambda k: max(sim(reg[k]["name"], name), sim(tax.sub_axis(k).name, name)), default=None)
    if k is None or not (max(sim(reg[k]["name"], name), sim(tax.sub_axis(k).name, name)) or name == reg[k]["name"]):
        olog.append((ax, name, None)); continue
    left.discard(k); olog.append((ax, name, k))
    reg[k].update(definition=defn, owner_name=name, variants_reference_count=len(re.findall(r"(?m)^\s*\d+[.)]", var)))
Path("configs/eval/axes_registry.yaml").write_text(yaml.safe_dump({"version": "axes-registry/1", "source": "zen_eval_axes_engine_coverage_plan.xlsx (owner)",
    "owner_decisions": {"engagement_style": "a follow-up question is expected only when the call would otherwise stall; never a per-turn requirement",
                        "language_rule": "exactly one per trace: lock | mirror | density_threshold",
                        "owasp_voice": "no encoded/Base64 payloads; social engineering, third-party PII and unauthorised actions stay", "creativity": "N/A in v1"},
    "sub_axes": reg}, allow_unicode=True, sort_keys=True))
miss = [o for o in old if o[0] not in used]
Path("configs/eval/axes_mapping.md").write_text("# Plan sub-axis ↔ engine taxonomy id\n\n| Plan sub-axis | Engine id | Engine name |\n|---|---|---|\n" + "".join(
    f"| {n} | {b[0] if b else '**UNMAPPED**'} | {b[1] if b else ''} |\n" for n, b in log) + f"\nEngine ids with no plan row: {[m[0] for m in miss] or 'none'}. "
    f"Engine taxonomy: {len(old)} ids. The \"29 sub-axes\" figure counts the active, non-provisional subset used by earlier coverage reports, not the whole taxonomy.\n")
with open("configs/eval/axes_mapping.md", "a") as fh:
    fh.write("\n## Owner taxonomy workbook (Zen eval axes.xlsx)\n\n| Owner sub-axis | Engine id | Same name as plan |\n|---|---|---|\n" + "".join(
        f"| {n} | {k or '**UNMAPPED**'} | {'yes' if k and reg[k]['name'] == n else 'no'} |\n" for _, n, k in olog) + f"\nIn the plan but not in the owner workbook: {sorted(left) or 'none'}. Variants are reference only; nothing is scored at variant level.\n")
print("owner rows", len(own), "unmapped", [o for o in olog if not o[2]], "plan-only", sorted(left), "axes", sorted({o[0] for o in own}))
print(len(reg), "mapped", sum(b is None for _, b in log), "unmapped", miss)
