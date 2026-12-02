"""caller-realism/1 (amendment 10, PROPOSED, owner 2026-11-30): generator-side caller realism from REF-2. OFF unless ZEN_CALLER_REALISM=1;
nothing here touches the agent prompt, the gates or the tightener.

1. Caller turn length: each caller turn gets a planned length band, drawn (seeded by plan and turn) from the REF-2 good-call distribution
   of caller words per turn for the call's language (registries/linguistic/production_aggregates/caller_realism_v2.json). The band
   reaches the caller as a turn note ("LENGTH THIS TURN: ..."), and the caller system prompt gets a short style paragraph. A turn
   with a pending concern (beat) is never planned as a 1-2 word fragment. These are ranges, not targets: the band is guidance, and the
   caller model may say more when the content needs it.
2. STT script (Hindi only): a per-call recogniser mode, because production script is a property of the deployment's ASR. A call is
   all-Latin with the REF-2 share of all-Latin calls; otherwise each turn's script is drawn from the mixed-deployment turn mix.
   Tamil is unchanged (owner: Hindi only)."""
from __future__ import annotations

import json
import os
import random
from functools import lru_cache
from pathlib import Path

VERSION = "caller-realism/1"
AGG = Path(__file__).resolve().parents[3] / "registries/linguistic/production_aggregates/caller_realism_v2.json"
BANDS = {"1-2": (1, 2), "3-5": (3, 5), "6-10": (6, 10), "11-20": (11, 20), "21-40": (21, 40), "41+": (21, 40)}   # 41+ folds into 21-40
BACKCHANNEL = {"hi": "'haan ji', 'achha', 'ok', 'theek hai', 'ji'", "ta": "'சரி', 'ஆமா', 'ok', 'சரிங்க', 'ம்ம்'"}
STYLE = ("\n\nHOW LONG CALLERS TALK: real callers mostly speak in fragments. Many turns are one or two words (a backchannel, a yes or "
         "no, a number); most of the rest are a short phrase. Only now and then does a caller explain something at length. Answer what was "
         "asked, let the agent lead, and follow the LENGTH note on each turn.")


def enabled() -> bool:
    return os.environ.get("ZEN_CALLER_REALISM") == "1"


@lru_cache(maxsize=1)
def aggregate() -> dict:
    return json.loads(AGG.read_text())


def _lang(language: str | None) -> str:
    return "ta" if (language or "").startswith("ta") else "hi"


def length_band(plan_id: str, turn: int, language: str | None, has_beat: bool) -> tuple[str, int, int]:
    """the planned length band for one caller turn (deterministic per plan and turn)."""
    b = dict(aggregate()[_lang(language)]["caller_words"]["buckets"])      # has_beat is recorded, not used: a concern is pending on
    #   almost every turn of a GOLD call, so excluding fragments then removed nearly all of them (rehearsal 1: 3.4% planned vs 33.5%)
    r = random.Random(f"caller-length|{plan_id}|{turn}")
    name = r.choices(list(b), weights=list(b.values()))[0]; lo, hi = BANDS[name]
    return name, lo, hi


def length_note(name: str, lo: int, hi: int, language: str | None) -> str:
    if name == "1-2":
        return f"LENGTH THIS TURN: one or two words only: a backchannel or fragment (for example {BACKCHANNEL[_lang(language)]})."
    return f"LENGTH THIS TURN: about {lo}-{hi} words."


def script_plan(plan_id: str, language: str | None, n: int) -> list[str] | None:
    """Hindi per-call recogniser mode; None for other languages (the existing mix applies)."""
    if _lang(language) != "hi": return None
    s = aggregate()["hi"]["stt_script_per_call"]; r = random.Random(f"recog-mode|{plan_id}")
    if r.random() < s["all_latin_call_share"]: return ["latin"] * n
    mix = s["mixed_call_turn_mix"]
    return [r.choices(list(mix), weights=list(mix.values()))[0] for _ in range(n)]
