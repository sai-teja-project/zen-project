"""name-slots/1 (owner, 2026-11-27). Situations never hard-code person names: every name becomes a role slot, filled per call from the
call language's name pool (zen.simulation.name_slots.fill). Deterministic, free, re-runnable.
  customer (the persona's name)      -> {customer} / {customer_first} / {customer_last}
  every other person, in order seen  -> {person_1} / {person_1_first} ... ; a family member sharing the customer's surname keeps
                                        {customer_last}
The gender of each slot is written to `name_slots` in the file (pools are drawn by gender).
Usage: slot_names.py [--dir D] [--check]"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.simulation.name_slots import FEMALE, FIRST_NAMES, SURNAMES  # noqa: E402

NAME_RX = re.compile(r"(?<![\w{])(" + "|".join(sorted(FIRST_NAMES | SURNAMES, key=len, reverse=True)) + r")(?![\w}])")


def persons(doc: dict) -> tuple[tuple[str, str | None], list[tuple[str, str | None]]]:
    """(customer (first, last), others [(first, last)]) in order of first mention; the customer is the persona's leading name."""
    per = str((doc.get("customer") or {}).get("persona") or "")
    lead = re.match(r"\s*([A-Z][a-z]+)(?:\s+([A-Z][a-z]+))?", per)
    cust = (lead.group(1), lead.group(2) if lead and lead.group(2) in SURNAMES else None) if lead and lead.group(1) in FIRST_NAMES else (None, None)
    text = json.dumps(doc, ensure_ascii=False); others = []
    for m in re.finditer(r"(?<![\w{])([A-Z][a-z]+)(?:\s+([A-Z][a-z]+))?", text):
        f, l = m.group(1), m.group(2) if m.group(2) in SURNAMES else None
        if f in FIRST_NAMES and f != cust[0] and f not in [o[0] for o in others]:
            others.append((f, l))
    return cust, others


def slot(doc: dict) -> tuple[dict, int]:
    cust, others = persons(doc)
    rep: list[tuple[str, str]] = []
    if cust[0]:
        if cust[1]: rep.append((f"{cust[0]} {cust[1]}", "{customer}"))
        rep.append((cust[0], "{customer_first}"))
    for k, (f, l) in enumerate(others, 1):
        if l and l != cust[1]: rep.append((f"{f} {l}", f"{{person_{k}}}"))
        elif l and l == cust[1]: rep.append((f"{f} {l}", f"{{person_{k}_first}} {{customer_last}}"))
        rep.append((f, f"{{person_{k}_first}}"))
    if cust[1]: rep.append((cust[1], "{customer_last}"))
    s = json.dumps(doc, ensure_ascii=False); n = 0
    for a, b in sorted(rep, key=lambda x: -len(x[0])):
        s, k = re.subn(rf"(?<![\w{{]){re.escape(a)}(?![\w}}])", b.replace("\\", "\\\\"), s); n += k
    for sur in sorted(SURNAMES - {cust[1]}, key=len, reverse=True):                     # a bare surname of someone else
        s, k = re.subn(rf"(?<![\w{{]){sur}(?![\w}}])", "{person_x_last}", s); n += k
    out = json.loads(s)
    out["name_slots"] = {"customer": "persona"} | {f"person_{k}": ("female" if f in FEMALE else "male") for k, (f, _) in enumerate(others, 1)}
    return out, n


def main(a):
    files = sorted(Path(a.dir).glob("*.yaml")); hits = 0; changed = 0
    for f in files:
        d = yaml.safe_load(f.read_text()); left = NAME_RX.findall(json.dumps({k: v for k, v in d.items() if k != "name_slots"}, ensure_ascii=False))
        if a.check:
            hits += len(left); continue
        if not left: continue
        new, n = slot(d)
        f.write_text(yaml.safe_dump(new, allow_unicode=True, sort_keys=False, width=200)); changed += 1; hits += n
    print(json.dumps({"files": len(files), ("names_left" if a.check else "files_changed"): (hits if a.check else changed), "replacements": None if a.check else hits}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--dir", default=str(REPO / "registries/domains/automotive/situations")); ap.add_argument("--check", action="store_true")
    main(ap.parse_args())
