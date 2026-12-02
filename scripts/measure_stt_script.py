"""stt-script-measure/1 (owner fix 4a, 2026-12-01): LOCAL, counts only. How production caller STT writes each language.

Reads ~/zen_private_prod/ref2/pool.jsonl (turns are [speaker, text]); caller turns only (speaker == "caller"). Nothing is printed or
written except aggregates. Per caller turn, letters are counted by script; a turn is
  native (>= 90% native-script letters), romanised (>= 90% Latin letters), mixed (otherwise), or no_letters.
Per call (>= 3 lettered caller turns): native | romanised | mixed by the same 90% rule over its turns' labels; "keeps one convention" =
all lettered turns share one label. Also: Latin-letter share inside native turns, English-sentence behaviour (Latin turns with >= 2 common
English function words, split by call convention), and number style (ASCII digits vs native digits vs number words).

Output: registries/linguistic/production_aggregates/stt_script_profile_v1.json (hi and ta; all domains and automotive).
"""
from __future__ import annotations

import collections
import json
import re
from pathlib import Path

POOL = Path.home() / "zen_private_prod/ref2/pool.jsonl"
OUT = Path(__file__).resolve().parents[1] / "registries/linguistic/production_aggregates/stt_script_profile_v1.json"
NATIVE = {"hi": (0x0900, 0x097F), "ta": (0x0B80, 0x0BFF)}
EN_FUNC = set("the is are was to of and for please my your can will what when this that have has with not you i".split())
NUM_WORDS = {"hi": ["एक", "दो", "तीन", "चार", "पांच", "पाँच", "दस", "बीस", "सौ", "हज़ार", "हजार", "लाख", "करोड़"],
             "ta": ["ஒன்று", "இரண்டு", "மூன்று", "நான்கு", "ஐந்து", "பத்து", "நூறு", "ஆயிரம்", "லட்சம்"]}


def label(text: str, lang: str) -> tuple[str, int, int]:
    lo, hi = NATIVE[lang]; n = sum(1 for ch in text if lo <= ord(ch) <= hi); l = sum(1 for ch in text if ch.isascii() and ch.isalpha())
    tot = n + l
    if tot == 0: return "no_letters", n, l
    return ("native" if n / tot >= 0.9 else "romanised" if l / tot >= 0.9 else "mixed"), n, l


def main() -> None:
    res = {}
    for scope in ("all", "automotive"):
        for lang in ("hi", "ta"):
            calls = collections.Counter(); keeps = 0; ncalls = 0; turn_lab = collections.Counter(); lat_in_native = []
            mixed_turns = collections.Counter(); mixed_switch = [0, 0]; mixed_driver = collections.Counter()
            en_sent = collections.Counter(); nums = collections.Counter()
            for line in open(POOL):
                d = json.loads(line)
                if d.get("language") != lang or (scope == "automotive" and d.get("domain") != "automotive"): continue
                labs = []
                for t in d.get("turns") or []:
                    if not (isinstance(t, (list, tuple)) and len(t) > 1 and t[0] == "caller"): continue
                    lab, n, l = label(t[1] or "", lang); turn_lab[lab] += 1
                    if lab == "no_letters": continue
                    labs.append(lab)
                    if lab == "native" and n + l: lat_in_native.append(l / (n + l))
                    words = re.findall(r"[a-z]+", (t[1] or "").lower())
                    if lab == "romanised" and sum(w in EN_FUNC for w in words) >= 2: en_sent["english_sentence_latin"] += 1
                    if re.search(r"\d", t[1] or ""): nums["ascii_digits"] += 1
                    if re.search(r"[०-९௦-௯]", t[1] or ""): nums["native_digits"] += 1
                    if any(w in (t[1] or "") for w in NUM_WORDS[lang]): nums["number_words"] += 1
                if len(labs) < 3: continue
                ncalls += 1; c = collections.Counter(labs)
                conv = "native" if c["native"] / len(labs) >= 0.9 else "romanised" if c["romanised"] / len(labs) >= 0.9 else "mixed"
                calls[conv] += 1; keeps += len(c) == 1
                if conv == "mixed":                   # what drives a switch inside mixed calls (owner fix 4a)
                    mixed_turns.update(labs); mixed_switch[0] += sum(1 for a, b in zip(labs, labs[1:]) if a != b); mixed_switch[1] += len(labs) - 1
                    for t in d.get("turns") or []:
                        if not (isinstance(t, (list, tuple)) and len(t) > 1 and t[0] == "caller"): continue
                        lab, _, _ = label(t[1] or "", lang)
                        if lab == "no_letters": continue
                        words = re.findall(r"[^\s]+", t[1] or ""); low = [w.lower() for w in words]
                        en = sum(w in EN_FUNC for w in low) >= 2; short = len(words) <= 2
                        idlike = all(re.fullmatch(r"[A-Za-z]{0,3}[-]?\d[\dA-Za-z-]*", w) for w in words) if words else False
                        kind = "english_sentence" if en else "id_or_number" if idlike else "short_1_2_words" if short else "other"
                        mixed_driver[f"{lab}|{kind}"] += 1
            res[f"{scope}/{lang}"] = {"calls_with_3plus_lettered_caller_turns": ncalls, "call_convention": dict(calls),
                                      "share_keeping_one_convention": round(keeps / ncalls, 3) if ncalls else None,
                                      "caller_turn_labels": dict(turn_lab),
                                      "latin_share_inside_native_turns_mean": round(sum(lat_in_native) / len(lat_in_native), 4) if lat_in_native else None,
                                      "english_sentences_in_latin_turns": dict(en_sent), "number_style_turns": dict(nums),
                                      "mixed_calls": {"turn_labels": dict(mixed_turns), "switch_rate_between_consecutive_turns": round(mixed_switch[0] / mixed_switch[1], 3) if mixed_switch[1] else None,
                                                      "label_by_turn_kind": dict(sorted(mixed_driver.items()))}}
    out = {"version": "stt-script-measure/1", "source": "~/zen_private_prod/ref2/pool.jsonl caller turns; local; counts only", "results": res,
           "note": "ta automotive has 4 calls: low n, no pass/fail (REF-2); other languages are not measured here and would be borrowed+tagged"}
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False)); print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
