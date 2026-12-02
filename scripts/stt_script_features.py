"""stt-script-features/1 (owner fix 4, 2026-12-01): per-turn SCRIPT FEATURES (labels and counts, no text) of generated calls, for the
KATs of fix 4. Caller turns: recognised text (stt_final). Agent turns: agent_generated delivered text. Synthetic GOLD-T5 calls only.
Usage: stt_script_features.py <calls_dir> <out.json>"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.simulation import stt_profile as SP  # noqa: E402
EN_FUNC = set("the is are was to of and for please my your can will what when this that have has with not you i ok okay yes no sir madam thank thanks".split())
NAT = {"hi-IN": (0x0900, 0x097F), "ta-IN": (0x0B80, 0x0BFF)}


def markers(lang: str) -> set[str]:
    d = yaml.safe_load((REPO / f"registries/languages/{lang}.yaml").read_text())
    return {m.lower() for m in d.get("romanized_markers") or []}


def loanwords_native(lang: str) -> set[str]:
    p = REPO / "registries/linguistic/l2_loanword_map.yaml"
    if not p.exists(): return set()
    d = yaml.safe_load(p.read_text()) or {}
    out = set()
    for k, v in (d.get(lang) or d.get(lang.split("-")[0]) or {}).items() if isinstance(d, dict) else []:
        if isinstance(v, str): out.add(v)
        elif isinstance(v, list): out.update(x for x in v if isinstance(x, str))
    return out


def features(text: str, lang: str, mk: set, ln: set) -> dict:
    lo, hi = NAT[lang]; t = text or ""
    n = sum(1 for ch in t if lo <= ord(ch) <= hi); l = sum(1 for ch in t if ch.isascii() and ch.isalpha())
    words = t.split(); low = [re.sub(r"[^\w-]", "", w.lower()) for w in words]
    label = "no_letters" if n + l == 0 else "native" if n / (n + l) >= 0.9 else "romanised" if l / (n + l) >= 0.9 else "mixed"
    nat_tok = sum(1 for w in words if any(lo <= ord(ch) <= hi for ch in w)); lat_tok = sum(1 for w in words if re.search(r"[A-Za-z]", w))
    return {"label": label, "words": len(words), "native_tokens": nat_tok, "latin_tokens": lat_tok, "english_sentence": sum(w in EN_FUNC for w in low) >= 2 or (bool(low) and all(w in EN_FUNC for w in low if w)),
            "id_or_number_only": bool(words) and all(re.fullmatch(r"[A-Za-z]{0,3}-?\d[\dA-Za-z-]*[.,]?", w) for w in words),
            "romanised_native_words": sum(1 for w in low if w in mk), "english_in_native_script": sum(1 for w in words if w in ln)}


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); res = {}
    for f in sorted(src.glob("*.json")):
        d = json.loads(f.read_text()); tr = d.get("trace") or {}; lang = tr.get("language")
        if lang not in NAT: continue
        mk, ln = markers(lang), loanwords_native(lang); caller, agent = [], []
        for e in tr.get("events") or []:
            if e.get("type") == "stt_final": caller.append(features(e.get("text") or "", lang, mk, ln))
            elif e.get("type") == "agent_generated":
                txt = e.get("delivered_text") or e.get("text") or e.get("raw_text") or ""
                agent.append({**features(txt, lang, mk, ln), **{"a02s03_" + k: v for k, v in SP.agent_turn_features(txt, lang).items()}})
        res[f.stem] = {"language": lang, "caller": caller, "agent": agent}
    out.write_text(json.dumps({"version": "stt-script-features/1", "source": str(src).replace(str(Path.home()), "~"), "calls": res}, indent=1))
    print(len(res), "calls")


if __name__ == "__main__":
    main()
