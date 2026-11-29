"""Deterministic text channel (channel-det/1, 2026-11-24). Replaces the recognition model in customer_mode=single: the
recogniser output is the spoken_latin text in transcript-format/2, plus the SAME labelled phenomena the runtime already
draws (stochastic mis-recognition, designed errors, endpoint splits). Text level only; not an acoustic model.
Error shapes (confusable digit, dropped word, lost tail) are hand-made assumptions, not production-calibrated."""
from __future__ import annotations

import hashlib
import random
import re

VERSION = "channel-det/1"
CONFUSE = {"1": "7", "7": "1", "2": "3", "3": "2", "5": "9", "9": "5", "6": "4", "4": "6", "8": "0", "0": "8"}


def received_numbers(text: str, rng) -> str:
    """Received-side number form (owner decision 2026-11-24): about 94% of numeric turns as digits, the rest in romanised words;
    reference-like digit groups vary ("4507", "45 07", "4 5 0 7"). Grouping shares are designed."""
    import yaml
    from pathlib import Path
    c = yaml.safe_load((Path(__file__).resolve().parents[3] / "configs/simulation/caller_acts.yaml").read_text())["received_numbers"]
    import os
    prof = c["profiles"][os.environ.get("ZEN_NUMBER_PROFILE", "legacy")]      # KeyError = unknown recogniser profile
    if not re.search(r"\d", text):
        return text
    if rng.random() >= prof["digits_share"]:
        from zen.validation.spoken_numbers import to_hi_roman

        def word(m):
            d = m.group(0).replace(",", "")
            return (" ".join(to_hi_roman(int(x)) if x != "0" else "zero" for x in d) if len(d) >= 4 and not d.endswith("00") else to_hi_roman(int(d))) if len(d) <= 9 else m.group(0)
        return re.sub(r"(?<=[A-Za-z])-?(?=\d)", " ", re.sub(r"\d[\d,]*", word, re.sub(r"(?<=[A-Za-z])-?(?=\d)", " ", text)))
    g = rng.choices(list(c["grouping"]), list(c["grouping"].values()))[0]

    def group(m):
        d = m.group(2); n = {"joined": len(d), "pairs": 2, "singles": 1}[g]
        return m.group(1) + " ".join(d[i:i + n] for i in range(0, len(d), n))
    return re.sub(r"(\b[A-Za-z]{1,4}[- ]?)(\d{4,10})\b", group, text)


class DeterministicRealiser:
    version = VERSION

    def __init__(self, seed: int | str = 0):
        self.seed, self.pending, self.changed, self.numeric, self.mechanism = seed, None, False, None, None

    def say(self, spoken_latin: str) -> None:
        """Latin-script form of the next utterance (from the customer turn)."""
        self.pending = spoken_latin

    async def realise(self, utterance, language, context, channel, degrade=None):
        base, self.pending = (self.pending or utterance), None
        rng = random.Random(hashlib.sha256(f"{self.seed}|{len(context)}|{utterance}".encode()).hexdigest())
        self.mechanism = None
        out, why = base, "recognised as said (script/format convention only)"
        if degrade == "incomplete_input":
            w = base.split(); out = " ".join(w[:max(1, (len(w) + 1) // 2)]); why = "end of utterance lost on the line"; self.mechanism = "tail_loss"
        elif degrade:                        # True (stochastic) or "recognition_error" (designed)
            out, why = self._number(base, rng)
            self.mechanism = "number_confusion" if out != base else None
            if out == base and degrade is True:
                w = base.split()
                if len(w) >= 4:
                    i = rng.randrange(1, len(w) - 1); out = " ".join(w[:i] + w[i + 1:]); why = "one word not recognised"; self.mechanism = "word_deletion"
        self.changed = out.split() != base.split()
        runs = lambda x: [re.sub(r"\D", "", m) for m in re.findall(r"\d[\d,]*", x)]
        a, b = runs(base), runs(out)
        self.numeric = ({"version": VERSION, "said_values": [int(x) for x in a if x], "recognised_values": [int(x) for x in b if x],
                         "unsaid_values_received": [int(y) for x, y in zip(a, b) if x != y]}
                        if self.changed and len(a) == len(b) and a != b else None)
        out = received_numbers(out.replace("…", " "), rng)      # formatting of what was recognised; never counted as an error
        return out, f"{VERSION}: {why}"

    @staticmethod
    def _number(text: str, rng) -> tuple[str, str]:
        spots = [m for m in re.finditer(r"\d", text)]
        if not spots:
            return text, "no number to mis-recognise"
        m = rng.choice(spots); new = CONFUSE[m.group(0)]
        if new == "0" and (m.start() == 0 or not text[m.start() - 1].isdigit()):
            new = "3"                          # never create a leading zero
        return text[:m.start()] + new + text[m.end():], f"confusable digit {m.group(0)}->{new}"
