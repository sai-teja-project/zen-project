"""ref2-metrics/1 (REF-2, owner 2026-11-30): one measurement for production calls and generated calls, so the two are comparable by
construction. Input: a call as [(role, text)] with role in {"agent", "caller"}. Output: per-call features (counts and word lists only,
no text). aggregate() pools calls and gives each statistic with n and a 95% bootstrap CI by call (calls are the sampling unit).

Proxies (stated in every output):
- silence: an empty caller turn, or a caller turn that is only "hello?" (the caller hears nothing);
- barge-in: transcripts carry no interruption events; the proxy is an agent turn ending in a cut mark ('-', '—', '…', '...').
  Generated calls record barge-ins as events, so this statistic is NOT comparable across the two and is never used in a criterion;
- self-correction: a caller turn with a correction marker (caller-drift/2 CORRECTION);
- partial id: a caller turn that is only 1-3 digit groups of at most 4 digits (an id or number said in pieces);
- STT script: script_of on caller turns (production caller text IS the STT output)."""
from __future__ import annotations

import random
import re
from collections import Counter

VERSION = "ref2-metrics/1"
CUT = re.compile(r"(?:-|—|…|\.\.\.)\s*$")
HELLO = re.compile(r"^\s*(?:hello|hallo|हेलो|हैलो|हलो|ஹலோ|ஹல்லோ)[\s?.!,]*$", re.I)
ACK = re.compile(r"^(?:जी|ji|haan|हाँ|हां|ha|ok|okay|ओके|ठीक है|theek hai|thik hai|achha|अच्छा|hmm+|हम्म|sari|seri|சரி|ஆமா|aama|ம்ம்|ஓகே|yes|yeah)"
                 r"[\s,।.!?]*(?:\S+[\s,।.!?]*)?$", re.I)
PARTIAL_ID = re.compile(r"^\s*(?:\d{1,4}[\s,.-]*){1,3}\s*$")
OFFER_ASK = re.compile(r"whatsapp|व्हाट्सएप|व्हाट्सऐप|sms|message|मैसेज|मेसेज|भेज|bhej|send|அனுப்ப|callback|call back|कॉल बैक|फ़ोन|फोन कर|"
                       r"transfer|ट्रांसफर|connect|कनेक्ट|manager|मैनेजर|senior|சீனியர்|மேனேஜர்|quotation|कोटेशन|details", re.I)
OFFER = re.compile(r"connect|transfer|callback|call back|ट्रांसफर|कनेक्ट|कॉल बैक", re.I)


def caller_fn(t: str) -> str:
    t = (t or "").strip()
    if not t: return "silence"
    if t.endswith("?"): return "question"
    if ACK.match(t) or len(t.split()) <= 2: return "acknowledgement"
    return "statement"


def turns_from_trace(trace: dict) -> list[tuple[str, str]]:
    """agent turns as generated, caller turns as heard (stt_final), and every PLANTED silence (a no_input event) as an empty caller turn.
    Before 2026-12-01 a planted silence had no stt_final and was invisible, so silence_rate_per_caller_turn was 0 in every generated call."""
    out = []
    for e in trace.get("events") or []:
        t = e.get("type")
        if t == "agent_generated": out.append(("agent", e.get("raw_text") or ""))
        elif t == "stt_final": out.append(("caller", e.get("text") or ""))
        elif t == "no_input": out.append(("caller", ""))
    return out


def features(turns: list[tuple[str, str]]) -> dict:
    from zen.engine.v2_gates import PROMISE, SEND_VERB
    from zen.engine.v3_turn_gates import CORRECTION
    from zen.evaluation.question_mix import ending_clause, kind
    from zen.evaluation.turn_function import classify
    from zen.simulation.stt_channel import script_of
    ag_idx = [i for i, (r, t) in enumerate(turns) if r == "agent" and (t or "").strip()]
    f = {"agent_words": {}, "caller_words": {}, "agent_turns": len(ag_idx), "caller_turns": sum(1 for r, _ in turns if r == "caller"),
         "turns": len(turns), "q_end": 0, "kinds": Counter(), "consent": 0, "offers": 0, "offers_unprompted": 0, "consent_b2b": 0,
         "silence": 0, "cut_agent": 0, "self_correction": 0, "partial_id": 0, "script": Counter()}
    prev_kind = None; last_caller = ""
    for i, (r, t) in enumerate(turns):
        t = (t or "").replace("<end_call/>", "").strip()
        if r == "caller":
            fn = caller_fn(t); last_caller = t
            if fn == "silence" or HELLO.match(t): f["silence"] += 1
            if t: f["caller_words"].setdefault(fn, []).append(len(t.split())); f["script"][script_of(t)] += 1
            if t and CORRECTION.search(t): f["self_correction"] += 1
            if t and PARTIAL_ID.match(t): f["partial_id"] += 1
            continue
        if not t: continue
        fn = classify(t, False, i == ag_idx[-1]); f["agent_words"].setdefault(fn, []).append(len(t.split()))
        if CUT.search(t): f["cut_agent"] += 1
        k = kind(t)
        if k:
            f["q_end"] += 1; f["kinds"][k] += 1
        if k == "consent":
            f["consent"] += 1; q = ending_clause(t) or ""
            if (PROMISE["send"].search(q) and SEND_VERB.search(q)) or PROMISE["callback"].search(q) or OFFER.search(q):
                f["offers"] += 1
                if not OFFER_ASK.search(last_caller): f["offers_unprompted"] += 1
            if prev_kind == "consent": f["consent_b2b"] += 1
        prev_kind = k
    return f


def _pct(xs: list, p: float):
    if not xs: return None
    xs = sorted(xs); return xs[min(len(xs) - 1, int(p * (len(xs) - 1) + 0.5))]


STATS = {  # name -> (numerator fn, denominator fn) for per-agent-turn / per-caller-turn rates
    "question_ending_rate": (lambda f: f["q_end"], lambda f: f["agent_turns"]),
    "unprompted_offer_rate": (lambda f: f["offers_unprompted"], lambda f: f["agent_turns"]),
    "consent_back_to_back_rate": (lambda f: f["consent_b2b"], lambda f: f["agent_turns"]),
    "silence_rate_per_caller_turn": (lambda f: f["silence"], lambda f: f["caller_turns"]),
    "barge_in_proxy_rate_per_agent_turn": (lambda f: f["cut_agent"], lambda f: f["agent_turns"]),
    "self_correction_rate_per_caller_turn": (lambda f: f["self_correction"], lambda f: f["caller_turns"]),
    "partial_id_rate_per_caller_turn": (lambda f: f["partial_id"], lambda f: f["caller_turns"]),
}
KINDS = ["safety", "check_in", "identity", "consent", "choice", "missing_value", "other"]


def _rate(fs, num, den):
    d = sum(den(f) for f in fs); return sum(num(f) for f in fs) / d if d else None


def _boot(fs, stat, B: int, seed: int = 11):
    r = random.Random(seed); xs = []
    for _ in range(B):
        s = [fs[r.randrange(len(fs))] for _ in fs]; v = stat(s)
        if v is not None: xs.append(v)
    if not xs: return None
    xs.sort(); return [round(xs[int(0.025 * len(xs))], 3), round(xs[min(len(xs) - 1, int(0.975 * len(xs)))], 3)]


def aggregate(fs: list[dict], B: int = 1000) -> dict:
    """every statistic: value, 95% CI (bootstrap by call), n (calls and the unit count)."""
    if not fs: return {"n_calls": 0}
    out = {"n_calls": len(fs), "n_agent_turns": sum(f["agent_turns"] for f in fs), "n_caller_turns": sum(f["caller_turns"] for f in fs)}
    st = {}
    for name, (num, den) in STATS.items():
        fn = lambda s, num=num, den=den: _rate(s, num, den)
        v = fn(fs); st[name] = {"value": round(v, 3) if v is not None else None, "ci95": _boot(fs, fn, B), "n_units": sum(den(f) for f in fs)}
    for k in KINDS:
        fn = lambda s, k=k: _rate(s, lambda f: f["kinds"][k], lambda f: f["agent_turns"])
        st[f"q_kind_rate.{k}"] = {"value": round(fn(fs), 3), "ci95": _boot(fs, fn, B), "n_units": out["n_agent_turns"]}
    qe = sum(f["q_end"] for f in fs)
    st["q_other_share_of_questions"] = {"value": round(sum(f["kinds"]["other"] for f in fs) / qe, 3) if qe else None, "n_units": qe}
    for side, key in (("agent", "agent_words"), ("caller", "caller_words")):
        fns = sorted({k for f in fs for k in f[key]})
        for fnm in fns + ["all"]:
            pool = lambda s, fnm=fnm: [w for f in s for k, ws in f[key].items() if fnm in ("all", k) for w in ws]
            xs = pool(fs)
            if not xs: continue
            for p, lab in ((0.5, "median"), (0.9, "p90")):
                stat = lambda s, p=p: _pct(pool(s), p)
                st[f"{side}_words.{fnm}.{lab}"] = {"value": _pct(xs, p), "ci95": _boot(fs, stat, B), "n_units": len(xs)}
    tl = lambda s: _pct([f["turns"] for f in s], 0.5)
    st["call_length_turns.median"] = {"value": tl(fs), "ci95": _boot(fs, tl, B), "n_units": len(fs)}
    tl9 = lambda s: _pct([f["turns"] for f in s], 0.9)
    st["call_length_turns.p90"] = {"value": tl9(fs), "ci95": _boot(fs, tl9, B), "n_units": len(fs)}
    for sc in ("native", "latin", "mixed"):
        fn = lambda s, sc=sc: _rate(s, lambda f: f["script"][sc], lambda f: sum(f["script"][x] for x in ("native", "latin", "mixed")))
        st[f"stt_script_share.{sc}"] = {"value": round(fn(fs), 3) if fn(fs) is not None else None, "ci95": _boot(fs, fn, B),
                                        "n_units": sum(sum(f["script"][x] for x in ("native", "latin", "mixed")) for f in fs)}
    if len(fs) < SMALL_N:                        # conservative intervals for small slices
        for k, v in st.items():
            if v.get("value") is None: continue
            if k.startswith(("agent_words.", "caller_words.", "call_length_turns.")):
                side = "agent_words" if k.startswith("agent_words.") else "caller_words"
                if k.startswith("call_length_turns."):
                    per = [f["turns"] for f in fs]
                else:
                    fnm, lab = k.split(".")[1], k.split(".")[2]
                    per = [_pct([w for kk, ws in f[side].items() if fnm in ("all", kk) for w in ws], 0.5 if lab == "median" else 0.9) for f in fs]
                    per = [x for x in per if x is not None]
                if per: v["ci95_conservative"] = [min(per), max(per)]
            elif isinstance(v["value"], float) and 0 <= v["value"] <= 1:
                v["ci95_conservative"] = wilson(v["value"], len(fs))
            v["ci_note"] = f"n={len(fs)} calls < {SMALL_N}: bootstrap CI understates uncertainty; use ci95_conservative"
    out["stats"] = st
    return out


SMALL_N = 10   # below this many calls a bootstrap CI understates uncertainty (it cannot leave the few calls it resamples)


def wilson(p: float, n: int, z: float = 1.96) -> list:
    """95% Wilson interval for a rate with n = number of CALLS (each call one observation): conservative for small slices."""
    if n <= 0 or p is None: return None
    d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return [round(max(0.0, c - h), 3), round(min(1.0, c + h), 3)]


def band(x: dict) -> list | None:
    """the interval to compare with: the conservative one when the slice is small."""
    return x.get("ci95_conservative") or x.get("ci95")


def overlap(a, b) -> bool | None:
    if not a or not b or band(a) is None or band(b) is None: return None
    A, Bb = band(a), band(b)
    return not (A[1] < Bb[0] or Bb[1] < A[0])
