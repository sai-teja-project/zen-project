"""Blind comparative realism review: for each (scenario, language, mode) one reviewer sees the A/B/C versions under
shuffled neutral labels and scores each independently (critic v2 dimensions) plus a realism ranking.

  python scripts/blind_compare.py render   # -> data/handoff/blind-compare/<key>.prompt.md (+ private key file)
  python scripts/blind_compare.py collect  # -> data/experiments/exp5/blind_results.json (de-blinded)
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

from zen.export.review import trace_markdown
from zen.paths import DATA
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl

ARMS = {"A": "pilot-v4.1", "B": "exp5-B", "C": "exp5-C"}
OUT = DATA / "handoff" / "blind-compare"
KEYS = DATA / "experiments" / "exp5" / "blind_keys.json"   # private: label -> arm
RES = DATA / "experiments" / "exp5" / "blind_results.json"

PROMPT = """You review synthetic customer-service phone calls for realism. Below are {n} calls about the SAME kind of
business situation in the same language, written by different methods. Judge each call on its own (they are not
expected to have the same events) and then rank them.

Score each call 1-5 on: linguistic_naturalness, behavioural_plausibility, interactional_authenticity,
business_correctness, causal_correctness.
Rules: a short, clean, ordinary call is fully realistic; never lower a score because a call is short, tidy,
cooperative or free of noise/interruptions/errors; never raise one for more events, emotion or complications. Lower
realism for drama added for its own sake, convenient coincidences, customers explaining their situation for no
reason, disturbances timed like tests, agents that over-summarise, apologise, narrate tools or close ritually, and
written-style sentences.

CUSTOMER SAID = what was really said; AGENT RECEIVED = speech-to-text; ⟦NOT HEARD⟧ = cut off before playback.

Output ONLY JSON: {{"calls": {{"<label>": {{"scores": {{...5 dims...}}, "realism_1_to_5": n,
"manufactured_signals": ["<quote + why>"], "logic_problems": ["<event id + problem>"]}}}},
"ranking_most_to_least_realistic": ["<label>", ...], "comment": "..."}}

{calls}
"""


def _pick(arm: str, scenario: str, lang: str, mode: str) -> Trace | None:
    ds = Dataset(ARMS[arm])
    cands = [t for t in read_jsonl(ds.raw, Trace) if t.scenario_id == scenario and t.language == lang and t.mode == mode]
    return sorted(cands, key=lambda t: t.trace_id)[-1] if cands else None   # repaired (-R1) sorts last


def render() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    KEYS.parent.mkdir(parents=True, exist_ok=True)
    keys = {}
    rng = random.Random(20261117)
    for t0 in read_jsonl(Dataset("exp5-B").raw, Trace):
        key = f"{t0.mode[:4]}_{t0.language}_{t0.scenario_id[9:]}"
        trio = {arm: _pick(arm, t0.scenario_id, t0.language, t0.mode) for arm in ARMS}
        trio = {a: t for a, t in trio.items() if t is not None}
        labels = ["X", "Y", "Z"][: len(trio)]
        order = list(trio)
        rng.shuffle(order)
        mapping = dict(zip(labels, order))
        calls = "\n\n".join(f"=== CALL {lab} ===\n" + trace_markdown(trio[arm]).split("\n", 3)[3] for lab, arm in mapping.items())
        (OUT / f"{key}.prompt.md").write_text("# SYSTEM\nIndependent reviewer. Output only JSON.\n\n# USER\n"
                                              + PROMPT.format(n=len(mapping), calls=calls), encoding="utf-8")
        keys[key] = {lab: {"arm": arm, "trace_id": trio[arm].trace_id} for lab, arm in mapping.items()}
        print(key, {lab: v["arm"] for lab, v in keys[key].items()})
    KEYS.write_text(json.dumps(keys, indent=1))


def collect() -> None:
    from zen.generation.generator import extract_json
    keys = json.loads(KEYS.read_text())
    out = {}
    for key, mapping in keys.items():
        f = OUT / f"{key}.response.json"
        if not f.exists():
            print("missing", key)
            continue
        data = extract_json(f.read_text(encoding="utf-8"))
        out[key] = {"calls": {mapping[lab]["arm"]: {**v, "trace_id": mapping[lab]["trace_id"]} for lab, v in data.get("calls", {}).items() if lab in mapping},
                    "ranking": [mapping[lab]["arm"] for lab in data.get("ranking_most_to_least_realistic", []) if lab in mapping],
                    "comment": data.get("comment", "")}
    RES.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"{len(out)} comparisons de-blinded -> {RES}")


if __name__ == "__main__":
    {"render": render, "collect": collect}[sys.argv[1]]()
