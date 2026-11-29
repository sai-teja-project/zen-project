"""neutralise-situations/1 (owner, 2026-11-27): stored situations are language-neutral; the language profile is the only
language source (plan language + v2_run.localise register)."""
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]


def test_no_situation_contains_indic_or_romanised_prose_or_language_names():
    sys.path.insert(0, str(REPO / "scripts"))
    import neutralise_situations as N
    bad = {}
    for f in sorted((REPO / "registries/domains/automotive/situations").glob("*.yaml")):
        d = yaml.safe_load(f.read_text())
        sp = d.get("speech_profile") or {}
        fl = [p for p, _ in N.flagged(d)]
        if fl or (isinstance(sp, dict) and sp.get("register") not in (None, N.REGISTER_NOTE)):
            bad[f.name] = fl[:3] or ["register not from the language profile"]
    assert not bad, f"{len(bad)} situations not neutral, e.g. {list(bad.items())[:3]}"


def test_language_profile_is_the_only_language_source(monkeypatch):
    import os
    sys.path.insert(0, str(REPO / "scripts"))
    saved = dict(os.environ)
    try:
        monkeypatch.setattr(sys, "argv", ["x", "--profile", "zen-v2-single"])
        import v2_run as R
        from zen.simulation.situation import load
        f = sorted((REPO / "registries/domains/automotive/situations").glob("*.yaml"))[0]
        s = load(f)
        for lang in ("hi-IN", "ta-IN"):
            out = R.localise(s.model_copy(update={"language": lang}), s.language, {"language": lang, "persona": {"name": "X Y"}})
            assert out.speech_profile["register"] == R.REGISTER[lang]
    finally:
        os.environ.clear(); os.environ.update(saved)
