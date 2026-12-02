"""meta-script-split/1 (owner 2026-12-01, ₹0, local): split the REF-2 pool's "en_or_unknown" and "other_indic" calls by the Unicode script
of their turn text. Counts only; no text is printed or written. A call takes the script holding >= 60% of its letters; Devanagari cannot
separate hi from mr, and Latin-only calls (English, or romanised Indic STT) stay "latin (language undetermined)".

Output: registries/meta/production_script_split.json (counts per original label x script, all domains and automotive).
"""
from __future__ import annotations

import collections
import json
from pathlib import Path

POOL = Path.home() / "zen_private_prod/ref2/pool.jsonl"
OUT = Path(__file__).resolve().parents[1] / "registries/meta/production_script_split.json"
RANGES = {"devanagari (hi/mr)": (0x0900, 0x097F), "bengali": (0x0980, 0x09FF), "gurmukhi": (0x0A00, 0x0A7F), "gujarati": (0x0A80, 0x0AFF),
          "odia": (0x0B00, 0x0B7F), "tamil": (0x0B80, 0x0BFF), "telugu": (0x0C00, 0x0C7F), "kannada": (0x0C80, 0x0CFF), "malayalam": (0x0D00, 0x0D7F)}


def script_of(text: str) -> str:
    c: collections.Counter = collections.Counter()
    for ch in text:
        o = ord(ch)
        if ch.isascii() and ch.isalpha(): c["latin"] += 1; continue
        for k, (lo, hi) in RANGES.items():
            if lo <= o <= hi: c[k] += 1; break
    if not c: return "no letters"
    k, n = c.most_common(1)[0]
    if n / sum(c.values()) < 0.6: return "mixed"
    return "latin (language undetermined)" if k == "latin" else k


def main() -> None:
    allc: dict = collections.defaultdict(collections.Counter); auto: dict = collections.defaultdict(collections.Counter)
    for l in open(POOL):
        d = json.loads(l); lab = d.get("language")
        if lab not in ("en_or_unknown", "other_indic"): continue
        txt = " ".join((t[1] if isinstance(t, (list, tuple)) and len(t) > 1 else "") for t in d.get("turns") or [])
        s = script_of(txt); allc[lab][s] += 1
        if d.get("domain") == "automotive": auto[lab][s] += 1
    out = {"version": "meta-script-split/1", "method": "local Unicode-script majority (>= 60% of letters); counts only",
           "all_domains": {k: dict(v.most_common()) for k, v in allc.items()}, "automotive": {k: dict(v.most_common()) for k, v in auto.items()},
           "note": "devanagari cannot separate hi from mr; latin covers English and romanised Indic STT"}
    OUT.write_text(json.dumps(out, indent=1)); print(json.dumps(out))


if __name__ == "__main__":
    main()
