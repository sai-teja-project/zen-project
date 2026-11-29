"""Deterministic correction-feature mining over the restricted colloquial corpus (2026-11-19). Treats each
native-annotator correction (formal -> said) as preference evidence and measures WHAT changed: verbosity (token ratio),
English insertion (Latin-token share delta), sentence restructuring (clause/sentence count delta), and the annotator's
stated reason category. Writes AGGREGATES only (no corpus text) to registries/linguistic/correction_features.json.
Model-based reason extraction (pragmatic meaning, appropriateness) is a later, separately approved step on
de-identified entries."""
import json, re, statistics as st
from collections import Counter, defaultdict
from pathlib import Path
from zen.linguistics.colloquial import load
from zen.linguistics.guidance import valid_example

E = load(Path("registries/linguistic/colloquial_register.jsonl"))
tok = lambda s: re.findall(r"\w+", s or "")
lat = lambda ts: sum(bool(re.fullmatch(r"[A-Za-z]+", t)) for t in ts) / max(1, len(ts))
sents = lambda s: max(1, len(re.findall(r"[.?!।]+", s or "")))
agg = defaultdict(lambda: {"n": 0, "ratio": [], "latin_delta": [], "sent_delta": [], "reasons": Counter(), "fewer_words": 0,
                           "more_english": 0, "less_english": 0})
for e in E:
    if valid_example(e, e.language, "agent") not in (None, "script"):
        continue
    f, c = tok(e.formal_phrase), tok(e.colloquial)
    if not f or not c:
        continue
    a = agg[e.language]; a["n"] += 1; a["reasons"][e.reason_category] += 1
    r = len(c) / len(f); d = lat(c) - lat(f)
    a["ratio"].append(r); a["latin_delta"].append(d); a["sent_delta"].append(sents(e.colloquial) - sents(e.formal_phrase))
    a["fewer_words"] += r < 0.9; a["more_english"] += d > 0.1; a["less_english"] += d < -0.1
out = {"version": "correction-features/1", "source": "colloquial_register.jsonl (restricted); aggregates only",
       "provenance": "empirical (native-annotator corrections of LLM AGENT speech, 9 non-automotive domains)", "languages": {}}
for l, a in sorted(agg.items()):
    n = a["n"]
    out["languages"][l] = {"entries": n, "median_length_ratio": round(st.median(a["ratio"]), 2),
                           "share_shorter": round(a["fewer_words"] / n, 2), "share_more_english": round(a["more_english"] / n, 2),
                           "share_less_english": round(a["less_english"] / n, 2),
                           "mean_sentence_delta": round(st.mean(a["sent_delta"]), 2),
                           "reason_categories": dict(a["reasons"].most_common())}
Path("registries/linguistic/correction_features.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
for l, v in out["languages"].items():
    print(l, {k: v[k] for k in ("entries", "median_length_ratio", "share_shorter", "share_more_english", "share_less_english")})
