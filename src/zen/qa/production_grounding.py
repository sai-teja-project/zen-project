"""Abstract production grounding (grounding-cards/1). Reads private calls locally; only counts leave this module. No model, no network.
The generation/held-out split is by agent (same hash as automotive_aggregates_v1); a held-out call is never used for a card."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

VERSION = "grounding-cards/2"      # 2: injected metadata messages are not caller speech (first user message of every stored call)
MIN_N = 50
EDGES = [(1, 1), (2, 3), (4, 6), (7, 9), (10, 14), (15, 20), (21, 30), (31, 45)]
ACK = re.compile(r"^(?:(?:haan|han|haa|ha|ji|hmm|ok|okay|achha|acha|accha|theek|thik|hai|bilkul|sahi|yes|bolo|boliye|hello|हाँ|हां|जी|अच्छा|ठीक|है|हम्म|बोलिए|हेलो)[\s.,?!।]*)+$", re.I)
QUESTION = re.compile(r"[?？]|\b(kya|kyun|kyon|kab|kahan|kaise|kitna|kitne|kitni|kaun|kaunsa|kis)\b|क्या|क्यों|कब|कहाँ|कैसे|कितन|कौन", re.I)
DONT_KNOW = re.compile(r"\b(pata nahi|nahi pata|yaad nahi|maloom nahi)\b|पता नहीं|याद नहीं|मालूम नहीं", re.I)
CALLBACK = re.compile(r"\b(baad mein|baad me|bad me)\b.*\b(call|baat)|\bcall back\b|बाद में", re.I)
IRRIT = re.compile(r"\b(kitni baar|pareshan|bekaar|time waste|kab tak)\b|कितनी बार|परेशान", re.I)
NUMBER = re.compile(r"\d{2,}")


META = re.compile(r"[{}\[\]<>_\n]|:\s|\bhttp")


def spoken(messages: list[dict], role: str = "user") -> list[str]:
    """Speech turns only: text of `role`, without markup-like runtime messages."""
    return [m["content"] for m in messages if m.get("role") == role and isinstance(m.get("content"), str) and m["content"].strip() and not META.search(m["content"])]


def half(agent_id: str) -> str:
    return "generation" if int(hashlib.sha256(f"split1|{agent_id}".encode()).hexdigest(), 16) % 2 == 0 else "heldout"


def fingerprint(turns: list[str]) -> str:
    return hashlib.sha256("|".join(re.sub(r"\W", "", t.lower()) for t in turns).encode()).hexdigest()


def phases(n: int) -> list[str]:
    return ["opening" if i < 2 else "closing" if i >= n - 2 else "middle" for i in range(n)]


def rates(turns: list[str]) -> dict[str, Any]:
    L = [len(t.split()) for t in turns]; n = len(L); r = lambda rx: round(sum(bool(rx.search(t)) for t in turns) / n, 4)
    b = [{"lo": a, "hi": z, "p": round(sum(a <= x <= (z if (a, z) != EDGES[-1] else 10**6) for x in L) / n, 4)} for a, z in EDGES]
    return {"n_turns": n, "ack_only": r(ACK), "question": r(QUESTION), "does_not_know": r(DONT_KNOW), "asks_call_later": r(CALLBACK), "irritation": r(IRRIT), "contains_number": r(NUMBER), "length_buckets": b}


BAD = {"phone": re.compile(r"(?<!\d)[6-9]\d{9}(?!\d)"), "plate": re.compile(r"\b[A-Z]{2}[ -]?\d{1,2}[ -]?[A-Z]{1,3}[ -]?\d{3,4}\b"), "identifier": re.compile(r"\b[A-Z]{2,4}-?\d{3,}\b"),
       "email": re.compile(r"\S+@\S+\.\S+"), "pincode": re.compile(r"(?<!\d)[1-9]\d{5}(?!\d)"), "address": re.compile(r"\b(flat|house|plot|sector|street|road|nagar|colony|floor) ?(no\.?|number)? ?\d+", re.I),
       "vocative": re.compile(r"\b(?!haan|theek|achha)[A-Za-z]{3,} ji\b", re.I), "honorific": re.compile(r"\b(Mr|Mrs|Ms|Shri|Smt)\.? [A-Z]"), "native_text": re.compile(r"[ऀ-෿]{3,}"), "long_text": re.compile(r"(?:\w+\W+){25,}")}


def reject(card: Any, names: set[str] = frozenset()) -> list[str]:
    """Why a card may not be stored. Pattern-based: lowers the risk, is not a proof of de-identification."""
    out = []

    def walk(o, path=""):
        if isinstance(o, dict):
            for k, v in o.items():
                walk(k, path); walk(v, f"{path}.{k}")
        elif isinstance(o, list):
            for v in o:
                walk(v, path)
        elif isinstance(o, str):
            out.extend(f"{path}: {k}" for k, rx in BAD.items() if rx.search(o))
            out.extend(f"{path}: known name" for w in re.findall(r"[A-Za-z]{3,}", o) if w.lower() in names)
    walk(card)
    return sorted(set(out))


def w1(a: list[int], b: list[int]) -> float:
    """Wasserstein-1 distance between two word-count samples (words)."""
    q = lambda v, p: sorted(v)[min(len(v) - 1, int(p * len(v)))]
    return round(sum(abs(q(a, (i + .5) / 200) - q(b, (i + .5) / 200)) for i in range(200)) / 200, 2)


def ks(a: list[int], b: list[int]) -> float:
    return round(max(abs(sum(x <= t for x in a) / len(a) - sum(x <= t for x in b) / len(b)) for t in set(a) | set(b)), 3)


def distance(real: list[str], synth: list[str]) -> dict[str, Any]:
    A, B = [len(t.split()) for t in real], [len(t.split()) for t in synth]; ra, rb = rates(real), rates(synth)
    return {"n_real": len(A), "n_synth": len(B), "length_w1_words": w1(A, B), "length_ks": ks(A, B),
            **{k: {"real": ra[k], "synth": rb[k], "diff": round(rb[k] - ra[k], 3)} for k in ("ack_only", "question", "does_not_know", "contains_number")}}
