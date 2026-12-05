"""Prompt-feeding registries vs production text: any word n-gram (default 6) shared with a production-derived string is a finding.
Counts and file paths only; never the text. Used as a blocking preflight check (owner 2026-12-05, incident 4)."""
from __future__ import annotations

import json
import re
from pathlib import Path

N = 6
WORD = re.compile(r"[\w']+", re.U)
SCAN_SUFFIX = {".yaml", ".yml", ".json", ".jsonl", ".md", ".txt", ".j2", ".prompt"}
# restricted corpora: production-derived by design, never injected raw (they are listed, not scanned)
RESTRICTED = {"registries/linguistic/colloquial_register.jsonl"}
SKIP_PARTS = {"__pycache__", ".git", "node_modules"}


def toks(s: str) -> list[str]:
    return [w.lower() for w in WORD.findall(s or "")]


def grams(s: str, n: int = N):
    t = toks(s)
    for i in range(len(t) - n + 1): yield hash(tuple(t[i:i + n]))


def prod_grams(strings, n: int = N) -> set:
    out: set = set()
    for s in strings:
        out.update(grams(s, n))
    return out


def _leaves(x):
    if isinstance(x, str): yield x
    elif isinstance(x, dict):
        for v in x.values(): yield from _leaves(v)
    elif isinstance(x, list):
        for v in x: yield from _leaves(v)


def file_texts(f: Path):
    try: raw = f.read_text(encoding="utf-8")
    except Exception: return
    if f.suffix == ".jsonl":
        for line in raw.splitlines():
            try: yield from _leaves(json.loads(line))
            except Exception: yield line
    elif f.suffix == ".json":
        try: yield from _leaves(json.loads(raw))
        except Exception: yield raw
    else: yield raw


def scan(roots: list[Path], pg: set, repo: Path, n: int = N) -> dict:
    """{'findings': [{'file', 'strings', 'grams'}], 'scanned': int, 'restricted_skipped': [..]}"""
    findings = []; scanned = 0; skipped = []
    for root in roots:
        files = [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.is_file())
        for f in files:
            if set(f.parts) & SKIP_PARTS or f.suffix not in SCAN_SUFFIX: continue
            rel = f.relative_to(repo).as_posix() if f.is_relative_to(repo) else f.as_posix()
            if rel in RESTRICTED: skipped.append(rel); continue
            scanned += 1; ns = 0; ng = 0
            for s in file_texts(f):
                hit = sum(1 for g in grams(s, n) if g in pg)
                if hit: ns += 1; ng += hit
            if ns: findings.append({"file": rel, "strings": ns, "grams": ng})
    return {"findings": findings, "scanned": scanned, "restricted_skipped": skipped, "n": n}
