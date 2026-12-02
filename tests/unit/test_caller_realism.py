"""caller-realism/1 (amendment 10, PROPOSED): off by default; on, Hindi gets a per-call recogniser mode and every caller turn a length band
drawn from the REF-2 distribution."""
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.simulation import caller_realism as CR  # noqa: E402
from zen.simulation.author_mode import recog_scripts  # noqa: E402


def test_off_by_default_changes_nothing(monkeypatch):
    # superseded by stt-profile/1 (owner fix 4, amendment A7): the script is a deployment property, so the flag no longer affects it
    monkeypatch.delenv("ZEN_CALLER_REALISM", raising=False)
    assert not CR.enabled()
    assert len(set(recog_scripts({"plan_id": "P-1"}, "hi-IN", 20))) == 1


def test_hindi_per_call_mode(monkeypatch):
    # stt-profile/1: one profile for the whole call, fixed by the deployment, identical for every plan of that deployment
    monkeypatch.setenv("ZEN_CALLER_REALISM", "1")
    for i in range(50):
        m = recog_scripts({"plan_id": f"P-{i}", "deployment_id": "DEP-SALES"}, "hi-IN", 30)
        assert len(set(m)) == 1 and m == recog_scripts({"plan_id": "other", "deployment_id": "DEP-SALES"}, "hi-IN", 30)
    assert CR.script_plan("P-1", "hi-IN", 10) is not None          # the old aggregate stays readable for reports


def test_tamil_script_unchanged(monkeypatch):
    monkeypatch.setenv("ZEN_CALLER_REALISM", "1")
    assert CR.script_plan("P-1", "ta-IN", 10) is None


def test_length_bands_follow_the_distribution():
    draws = Counter(CR.length_band(f"P-{i}", t, "hi-IN", True)[0] for i in range(300) for t in range(10))
    n = sum(draws.values()); b = CR.aggregate()["hi"]["caller_words"]["buckets"]
    assert abs(draws["1-2"] / n - b["1-2"]) < 0.03 and abs(draws["6-10"] / n - b["6-10"]) < 0.03
    assert CR.length_band("P-1", 3, "hi-IN", False) == CR.length_band("P-1", 3, "hi-IN", True)   # deterministic; beat not used
    assert "one or two words" in CR.length_note("1-2", 1, 2, "ta-IN") and "சரி" in CR.length_note("1-2", 1, 2, "ta-IN")
