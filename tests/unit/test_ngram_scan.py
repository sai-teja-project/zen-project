import json
from pathlib import Path

from zen.privacy import ngram_scan as N


def test_scan_finds_six_gram_overlap_and_ignores_five(tmp_path):
    prod = ["one two three four five six seven eight"]; pg = N.prod_grams(prod)
    (tmp_path / "a.yaml").write_text("x: 'zzz one two three four five six yyy'\n")      # 6-gram overlap
    (tmp_path / "b.yaml").write_text("x: 'one two three four five'\n")                   # only 5 words
    r = N.scan([tmp_path], pg, tmp_path)
    assert [f["file"] for f in r["findings"]] == ["a.yaml"] and r["findings"][0]["grams"] == 1
    assert "one two" not in json.dumps(r)                                                 # counts and paths only


def test_check_blocks_unlisted_pending_and_growth():
    import importlib.util
    spec = importlib.util.spec_from_file_location("prs", Path(__file__).resolve().parents[2] / "scripts/prompt_registry_scan.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    r = {"findings": [{"file": "new.yaml", "grams": 1}, {"file": "p.yaml", "grams": 2}, {"file": "g.yaml", "grams": 5}, {"file": "ok.yaml", "grams": 3}]}
    base = {"files": {"p.yaml": {"status": "pending_owner", "max_grams": 2}, "g.yaml": {"status": "owner_approved", "max_grams": 4}, "ok.yaml": {"status": "owner_approved", "max_grams": 3}}}
    out = m.problems(r, base)
    assert len(out) == 3 and not any("ok.yaml" in x for x in out)
