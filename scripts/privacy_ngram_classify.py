"""Incident 4 follow-up (owner 2026-12-05): classify every >=6-word overlap between prompt-feeding text (annotator corpus, skills, other registries, the 4 screen strings)
and PRODUCTION CALLS, without printing any text. Frequency = number of distinct production calls (call_id) containing the overlap as a contiguous word sequence
(primary call files only, so derived copies do not inflate it). Class: generic (stock phrase: no digit, no name-like or rare word, in >= GENERIC_MIN calls) vs identifying.
Heuristic, so the owner reviews the generic list. Private output: ~/zen_private_prod/privacy_review/ (hash ids, class, frequency, source file; never text); counts to stdout.
Usage: privacy_ngram_classify.py run"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
PROD = Path.home() / "zen_private_prod"; OUT = PROD / "privacy_review"
CALL_FILES = ["interactions-2026-11-20/calls.jsonl", "good_calls/good_calls.jsonl", "good_calls/good_nonhindi_sample.jsonl", "multilingual/multilingual_calls.jsonl", "balanced_good_calls.jsonl", "agent_sample.jsonl", "auto_sample.jsonl"]
WORD = re.compile(r"[^\W_]+(?:'[^\W_]+)?", re.U); N = 6; GENERIC_MIN = 5; RARE_DF = 3
NAME_KEYS = {"name", "dealer", "dealership", "brand", "make", "model", "city", "branch", "location", "showroom", "area", "locality", "variant"}


def leaves(x):
    if isinstance(x, str): yield x
    elif isinstance(x, dict):
        for v in x.values(): yield from leaves(v)
    elif isinstance(x, list):
        for v in x: yield from leaves(v)


def toks(s: str) -> list[str]: return WORD.findall(s or "")


def gazetteer() -> set:
    g: set = set()
    def walk(x, key=""):
        if isinstance(x, dict):
            for k, v in x.items(): walk(v, str(k).lower())
        elif isinstance(x, list):
            for v in x: walk(v, key)
        elif isinstance(x, str) and key in NAME_KEYS:
            for t in toks(x):
                if len(t) >= 3: g.add(t.lower())
    import yaml
    for f in (REPO / "registries/domains").rglob("*"):
        if f.suffix in (".yaml", ".yml", ".json") and f.stat().st_size < 3_000_000:
            try: walk(yaml.safe_load(f.read_text(encoding="utf-8")) if f.suffix != ".json" else json.loads(f.read_text(encoding="utf-8")))
            except Exception: pass
    return g


class Calls:
    def __init__(self):
        self.turns: list[list[list[str]]] = []; self.post: dict[int, set] = collections.defaultdict(set); self.df: collections.Counter = collections.Counter(); seen = set()
        for rel in CALL_FILES:
            f = PROD / rel
            if not f.exists(): continue
            for ln, line in enumerate(f.read_text(encoding="utf-8").splitlines()):
                if not line.strip(): continue
                try: d = json.loads(line)
                except Exception: continue
                key = str(d.get("call_id") or f"{rel}:{ln}")
                if key in seen: continue
                seen.add(key); src = d.get("turns") if d.get("turns") is not None else d.get("chat_history")
                tl = [[w.lower() for w in toks(s)] for s in leaves(src if src is not None else d)]; tl = [t for t in tl if t]
                ci = len(self.turns); self.turns.append(tl); ws = set()
                for t in tl:
                    ws.update(t)
                    for i in range(len(t) - N + 1): self.post[hash(tuple(t[i:i + N]))].add(ci)
                for w in ws: self.df[w] += 1
        self.n = len(self.turns)

    def freq(self, span: list[str]) -> int:
        gs = [hash(tuple(span[i:i + N])) for i in range(len(span) - N + 1)]
        if any(g not in self.post for g in gs): return 0
        cand = set.intersection(*[self.post[g] for g in sorted(gs, key=lambda g: len(self.post[g]))[:3]]); k = len(span); c = 0
        for ci in cand:
            if any(any(t[i:i + k] == span for i in range(len(t) - k + 1)) for t in self.turns[ci]): c += 1
        return c


def classify(orig: list[str], freq: int, calls: Calls, gaz: set) -> tuple[str, list[str]]:
    why = []; low = [w.lower() for w in orig]
    if any(ch.isdigit() for w in orig for ch in w): why.append("digit")
    if any(w[0].isupper() and w[1:].islower() and w.lower() != "i" and i > 0 for i, w in enumerate(orig) if w.isascii() and len(w) > 1): why.append("capitalised_word")
    if any(w in gaz for w in low): why.append("gazetteer_name")
    if any(calls.df.get(w, 0) <= RARE_DF for w in low): why.append("rare_word")
    if freq < GENERIC_MIN: why.append("low_frequency")
    return ("generic" if not why else "identifying"), why


def spans_of(text: str, calls: Calls):
    o = WORD.findall(text or ""); t = [w.lower() for w in o]; cov = [False] * len(t)
    for i in range(len(t) - N + 1):
        if hash(tuple(t[i:i + N])) in calls.post:
            for j in range(i, i + N): cov[j] = True
    i = 0
    while i < len(t):
        if cov[i]:
            j = i
            while j < len(t) and cov[j]: j += 1
            if j - i >= N and calls.freq(t[i:j]) > 0: yield o[i:j], t[i:j]
            i = j
        else: i += 1


def main() -> int:
    import yaml
    sys.path.insert(0, str(REPO / "src")); from zen.privacy import ngram_scan as NS
    OUT.mkdir(parents=True, exist_ok=True); os.chmod(OUT, 0o700)
    calls = Calls(); gaz = gazetteer(); print("production calls indexed", calls.n, "gazetteer words", len(gaz))
    sources = [REPO / "registries/linguistic/colloquial_register.jsonl", REPO / "registries/linguistic/colloquial_sanitized.jsonl"] + sorted((REPO / "registries/linguistic/skills").glob("*.yaml"))
    base = json.loads((REPO / "registries/privacy/ngram_baseline.json").read_text())["files"]; others = [REPO / k for k in base if (REPO / k) not in sources]
    rows = []; per_file = {}
    for f in sources + others:
        rel = f.relative_to(REPO).as_posix(); seen: dict = {}
        for s in NS.file_texts(f):
            for o, t in spans_of(s, calls):
                h = hashlib.sha1(" ".join(t).encode()).hexdigest()[:12]
                if h in seen: seen[h]["occurrences"] += 1; continue
                fr = calls.freq(t); cl, why = classify(o, fr, calls, gaz); seen[h] = {"id": h, "file": rel, "class": cl, "frequency_calls": fr, "words": len(t), "reasons": why, "occurrences": 1}
        rows += list(seen.values()); per_file[rel] = collections.Counter(r["class"] for r in seen.values())
    # the 4 screen strings
    sc = []
    R = Path.home() / "zen_experiments/screen-hydrogen/quarantine"
    from zen.privacy.prod_index import index; ix = index()
    for job, ev in [("f1-hydrogen__P2911-013", 6), ("f1-neon__P2911-005", 9), ("f1-neon__P2911-006", 25), ("f1-neon__P2911-013", 14)]:
        c = json.loads(next((R / job / "calls").glob("*.json")).read_text()); text = c["trace"]["events"][ev]["raw_text"]
        for x in set(ix.find(text)):
            if len(x.split()) > 5 or ix.counts[x] < 5:
                o = WORD.findall(x); t = [w.lower() for w in o]; fr = calls.freq(t) if len(t) >= N else 0; cl, why = classify(o, fr, calls, gaz)
                sc.append({"id": hashlib.sha1(" ".join(t).encode()).hexdigest()[:12], "file": f"screen call {job}", "class": cl, "frequency_calls": fr, "words": len(t), "reasons": why, "prod_index_records": ix.counts[x]})
    (OUT / "INCIDENT4_CLASSIFICATION.json").write_text(json.dumps({"calls_indexed": calls.n, "generic_min_calls": GENERIC_MIN, "rare_word_df": RARE_DF, "rows": rows, "screen_strings": sc}, indent=1)); os.chmod(OUT / "INCIDENT4_CLASSIFICATION.json", 0o600)
    tot = collections.Counter(r["class"] for r in rows); print("distinct overlaps:", len(rows), dict(tot)); print("screen strings:", [(s["class"], s["frequency_calls"], s["reasons"]) for s in sc])
    for rel, c in sorted(per_file.items(), key=lambda x: -sum(x[1].values()))[:12]: print(rel, dict(c))
    fb = collections.Counter(("1-2" if r["frequency_calls"] <= 2 else "3-4" if r["frequency_calls"] <= 4 else "5-19" if r["frequency_calls"] < 20 else "20+", r["class"]) for r in rows); print("freq buckets:", dict(fb))
    why = collections.Counter(w for r in rows if r["class"] == "identifying" for w in r["reasons"]); print("identifying reasons:", dict(why)); return 0


if __name__ == "__main__":
    sys.exit(main())
