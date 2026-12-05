"""Prompt-feeding registries vs production text (incident 4, owner 2026-12-05): any >=6-word n-gram shared with a production-derived string is a finding.
Counts and paths only. `report` writes docs/privacy/NGRAM_SCAN.json; `check` compares against registries/privacy/ngram_baseline.json and is REPORT-ONLY since the owner decision of
2026-12-05 (overlaps with production stay; the 74 files are owner_approved): it lists unlisted files and growth beyond the recorded max, and always exits 0. The privacy guard (every route) is the blocking control.
Usage: prompt_registry_scan.py report|check|baseline"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
BASE = REPO / "registries/privacy/ngram_baseline.json"; REPORT = REPO / "docs/privacy/NGRAM_SCAN.json"
ROOTS = ["registries", "prompts", "configs"]


def run_scan() -> dict:
    from zen.privacy.prod_index import index
    from zen.privacy import ngram_scan as N
    pg = N.prod_grams(index().counts); r = N.scan([REPO / x for x in ROOTS if (REPO / x).exists()], pg, REPO)
    return r


def problems(r: dict, base: dict) -> list[str]:
    out = []; files = base.get("files", {})
    for f in r["findings"]:
        b = files.get(f["file"])
        if b is None: out.append(f"{f['file']}: {f['grams']} production 6-gram(s), not in the baseline")
        elif b.get("status") != "owner_approved": out.append(f"{f['file']}: {f['grams']} production 6-gram(s), status {b.get('status')}")
        elif f["grams"] > b.get("max_grams", 0): out.append(f"{f['file']}: grew from {b.get('max_grams')} to {f['grams']} production 6-gram(s)")
    return out


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"; r = run_scan()
    if cmd == "report":
        REPORT.parent.mkdir(parents=True, exist_ok=True); REPORT.write_text(json.dumps({"n": r["n"], "scanned": r["scanned"], "restricted_not_scanned": r["restricted_skipped"], "files_with_hits": len(r["findings"]), "findings": r["findings"]}, indent=1)); print("files with hits", len(r["findings"]), "of", r["scanned"]); return 0
    if cmd == "baseline":                                           # records the CURRENT state as pending_owner; the owner approves per file
        old = json.loads(BASE.read_text()) if BASE.exists() else {"files": {}}
        files = {f["file"]: {"max_grams": f["grams"], "status": old["files"].get(f["file"], {}).get("status", "pending_owner")} for f in r["findings"]}
        BASE.write_text(json.dumps({"version": "ngram-baseline/1", "n": r["n"], "note": "owner approval per file is required; pending_owner is blocking", "files": files}, indent=1)); print("baseline files", len(files)); return 0
    p = problems(r, json.loads(BASE.read_text()) if BASE.exists() else {})
    for x in p: print("REPORT-ONLY:", x)
    print("ngram scan:", "report-only", f"({len(p)} item(s) differ from the approved baseline; {len(r['findings'])} files with hits of {r['scanned']})"); return 0


if __name__ == "__main__":
    sys.exit(main())
