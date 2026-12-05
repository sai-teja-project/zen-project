"""Owner check 2026-12-05: does any TRACKED file contain personal details that occur in production (phone numbers, vehicle registrations, long ids, person names)?
Production side: regex extraction over the production folder's text; values are held only as hashes in memory. Tracked side: every text file in `git ls-files`.
Prints file path and match counts per class; never a value. Name matching is heuristic (honorific-introduced names, >=4 letters, not a common word in the tracked tree), so it over-reports.
Usage: pii_tracked_check.py"""
from __future__ import annotations

import collections
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; PROD = Path.home() / "zen_private_prod"
PHONE = re.compile(r"(?<![\d.])(?:\+?91[\s-]?)?([6-9]\d{4}[\s-]?\d{5})(?![\d])")
REG = re.compile(r"\b([A-Z]{2})[\s-]?(\d{1,2})[\s-]?([A-Z]{1,3})[\s-]?(\d{4})\b")
LONGID = re.compile(r"\b(?=[A-Za-z0-9-]*\d)(?=[A-Za-z0-9-]*[A-Za-z]|\d{9,})[A-Za-z0-9-]{9,24}\b")
NAME = re.compile(r"\b(?:Mr|Mrs|Ms|Mister|Sir|Madam|Madame|Shri|Smt|Dr)\.?\s+([A-Z][a-z]{3,})(?:\s+([A-Z][a-z]{3,}))?")
H = lambda s: hashlib.sha1(s.encode()).hexdigest()[:16]
norm = lambda s: re.sub(r"[\s-]", "", s)


CALL_FILES = ["interactions-2026-11-20/calls.jsonl", "good_calls/good_calls.jsonl", "good_calls/good_nonhindi_sample.jsonl", "multilingual/multilingual_calls.jsonl", "balanced_good_calls.jsonl", "agent_sample.jsonl", "auto_sample.jsonl"]   # primary production files only (derived copies hold our own synthetic text)


def prod_text():
    for f in [PROD / r for r in CALL_FILES]:
        if not f.is_file(): continue
        try:
            with f.open(encoding="utf-8", errors="ignore") as fh:
                for line in fh: yield line
        except Exception: pass


def main() -> int:
    ph, rg, ids, nm = set(), set(), set(), set()
    for line in prod_text():
        for m in PHONE.finditer(line): ph.add(H(norm(m.group(1))))
        for m in REG.finditer(line): rg.add(H("".join(m.groups())))
        for m in LONGID.finditer(line): ids.add(H(m.group(0).lower()))
        for m in NAME.finditer(line):
            for g in m.groups():
                if g: nm.add(H(g.lower()))
    files = [f for f in subprocess.run(["git", "ls-files"], cwd=REPO, capture_output=True, text=True).stdout.splitlines()]
    tracked = {}
    for rel in files:
        p = REPO / rel
        if not p.is_file() or p.stat().st_size > 20_000_000: continue
        try: tracked[rel] = p.read_text(encoding="utf-8")
        except Exception: continue
    df = collections.Counter()
    for t in tracked.values():
        for w in set(re.findall(r"\b[A-Z][a-z]{3,}\b", t)): df[H(w.lower())] += 1
    res = {k: {} for k in ("phone", "registration", "long_id", "person_name")}; common = {h for h, n in df.items() if n > 25}
    for rel, t in tracked.items():
        c = {k: 0 for k in res}
        for m in PHONE.finditer(t): c["phone"] += H(norm(m.group(1))) in ph
        for m in REG.finditer(t): c["registration"] += H("".join(m.groups())) in rg
        for m in LONGID.finditer(t): c["long_id"] += H(m.group(0).lower()) in ids
        for w in re.findall(r"\b[A-Z][a-z]{3,}\b", t):
            h = H(w.lower()); c["person_name"] += (h in nm and h not in common)
        for k, v in c.items():
            if v: res[k][rel] = v
    print("production values held (hashed): phones", len(ph), "regs", len(rg), "ids", len(ids), "honorific names", len(nm), "| tracked text files", len(tracked))
    for k, d in res.items(): print(f"{k}: files {len(d)}, matches {sum(d.values())}")
    for k, d in res.items():
        for rel, n in sorted(d.items(), key=lambda x: -x[1])[:25]: print(f"  {k}\t{rel}\t{n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
