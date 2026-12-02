"""meta-mine/1 (M-META Phase 0, item 5): production aggregate miner, LOCAL ONLY, dry run, counts only.

Method (proposed, clarification 4): fully local rules. No production text is sent to any API and none is printed or written to the
repo. Reads ~/zen_private_prod/ref2/pool.jsonl (the REF-2 pool; turns are [speaker, text] pairs; no tool-call logs exist in it),
keeps automotive calls, and labels each call's intent sequence with a keyword lexicon (code, not catalog content) per use-case
family. Consecutive identical labels collapse; the sequence gives scenarios-per-call and transition counts.

Outputs:
- --out (repo): aggregates only: n, labelled share, scenarios-per-call distribution, transition counts between use-case families,
  direction split (direction is null for every automotive pool call, reported as unknown), per-language n.
- ~/zen_private_prod/meta_labelling/handcheck_sample.jsonl (private, 600): 30 call keys + their rule labels for the owner's hand
  check. Precision is reported only after that check; until then these counts are NOT used (clarification 4).
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import random
import re
from pathlib import Path

VERSION = "meta-mine/2"   # /2 (owner 2026-12-01): labelled share and transitions per language; Tamil weights borrowed, never observed
POOL = Path.home() / "zen_private_prod/ref2/pool.jsonl"
PRIV = Path.home() / "zen_private_prod/meta_labelling"
LEX = {   # use-case family -> keywords (Roman, Devanagari, Tamil, English); matched case-insensitively on word boundaries where possible
    "sales": ["on-road", "on road", "ex-showroom", "variant", "test drive", "टेस्ट ड्राइव", "ऑन रोड", "exchange", "एक्सचेंज", "booking amount", "showroom", "ஷோரூம்"],
    "service": ["service", "सर्विस", "சர்வீஸ்", "appointment", "job card", "जॉब कार्ड", "workshop", "वर्कशॉप", "pick-up", "pickup", "estimate", "एस्टिमेट"],
    "finance": ["emi", "ईएमआई", "loan", "लोन", "லோன்", "finance", "फाइनेंस", "down payment", "डाउन पेमेंट", "interest rate"],
    "insurance": ["insurance", "इंश्योरेंस", "இன்சூரன்ஸ்", "renewal", "रिन्यूअल", "claim", "क्लेम", "policy expir"],
    "rsa": ["towing", "टोइंग", "breakdown", "ब्रेकडाउन", "puncture", "पंक्चर", "roadside", "battery dead", "flat tyre"],
    "complaint": ["complaint", "शिकायत", "கம்ப்ளைன்ட்", "escalat", "manager se baat", "not satisfied"],
    "delivery": ["delivery", "डिलीवरी", "டெலிவரி", "waiting period", "वेटिंग"],
}
_RX = {k: re.compile("|".join(re.escape(w) for w in ws), re.I) for k, ws in LEX.items()}


def label_turns(turns: list) -> list[str]:
    seq: list[str] = []
    for t in turns:
        text = t[1] if isinstance(t, (list, tuple)) and len(t) > 1 else (t.get("text") if isinstance(t, dict) else str(t))
        hits = [k for k, rx in _RX.items() if rx.search(text or "")]
        if len(hits) == 1 and (not seq or seq[-1] != hits[0]): seq.append(hits[0])
    return seq


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="registries/meta/production_aggregates_dryrun.json")
    ap.add_argument("--sample", type=int, default=30); a = ap.parse_args()
    n, lab, by_lang = 0, 0, collections.Counter(); per_call = collections.Counter(); trans = collections.Counter(); sample = []
    lab_lang = collections.Counter(); trans_lang: dict = collections.defaultdict(collections.Counter)
    rows = []
    with open(POOL) as f:
        for l in f:
            d = json.loads(l)
            if d.get("domain") != "automotive": continue
            n += 1; by_lang[str(d.get("language"))] += 1
            seq = label_turns(d.get("turns") or [])
            per_call[len(seq)] += 1
            lg = str(d.get("language"))
            if seq: lab += 1; lab_lang[lg] += 1
            for x, y in zip(seq, seq[1:]): trans[f"{x}->{y}"] += 1; trans_lang[lg][f"{x}->{y}"] += 1
            rows.append((d["key"], seq))
    rng = random.Random(20261201)
    for k, seq in rng.sample(rows, min(a.sample, len(rows))): sample.append({"key": k, "rule_labels": seq, "owner_check": None})
    PRIV.mkdir(parents=True, exist_ok=True); os.chmod(PRIV, 0o700)
    sp = PRIV / "handcheck_sample.jsonl"; sp.write_text("".join(json.dumps(s) + "\n" for s in sample)); os.chmod(sp, 0o600)
    agg = {"version": VERSION, "dry_run": True, "used_for_selection": False,
           "why_not_used": "precision not yet measured on the owner's hand-checked sample (clarification 4)",
           "source": "~/zen_private_prod/ref2/pool.jsonl (automotive only); local rules, no model, no text leaves the machine",
           "n_calls": n, "by_language": dict(by_lang), "labelled_calls": lab,
           "labelled_by_language": {lg: {"calls": by_lang[lg], "labelled": lab_lang[lg], "share": round(lab_lang[lg] / by_lang[lg], 3) if by_lang[lg] else 0.0} for lg in sorted(by_lang)},
           "transitions_by_language": {lg: dict(c.most_common()) for lg, c in sorted(trans_lang.items())},
           "locale_evidence": {loc: ("observed (if precision >= 0.8)" if lab_lang[lg] >= 30 else "borrowed_from_hi_en (never observed)")
                               for loc, lg in (("hi-IN", "hi"), ("ta-IN", "ta"))},
           "intents_per_call": {str(k): v for k, v in sorted(per_call.items())}, "transitions": dict(trans.most_common()),
           "direction": {"unknown": n, "note": "the pool has no direction field for automotive calls; a direction rule needs the deployer metadata"},
           "tool_call_logs": "none in the pool", "handcheck_sample": "30 keys in ~/zen_private_prod/meta_labelling (private)"}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(json.dumps(agg, indent=1))
    print(json.dumps({k: agg[k] for k in ("n_calls", "labelled_calls", "labelled_by_language", "locale_evidence")}))


if __name__ == "__main__":
    main()
