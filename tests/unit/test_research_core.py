"""Splits/leakage, cluster-aware statistics, immutable releases."""
import json

import pytest

from zen.engine.release import build_manifest, verify_manifest
from zen.engine.splits import leakage, split_of
from zen.evaluation.stats import cluster_bootstrap, paired_difference, report


def test_split_is_stable_and_cluster_level():
    assert split_of("FAM-1") == split_of("FAM-1")
    assert {split_of(f"FAM-{i}") for i in range(200)} == {"dev", "test", "reserved"}


def test_cluster_bootstrap_counts_clusters_not_checkpoints():
    rows = [{"cluster": "A", "verdict": "PASS"}] * 50 + [{"cluster": "B", "verdict": "FAIL"}] + [{"cluster": "C", "verdict": "BLOCKED"}]
    r = cluster_bootstrap(rows, n=500)
    assert r["clusters"] == 2 and r["excluded"] == 1
    lo, hi = r["ci95"]
    assert lo < 0.5 < hi or hi - lo > 0.3      # two clusters: wide interval despite 51 checkpoints


def test_paired_difference_and_critical_reporting():
    a = [{"cluster": f"C{i}", "verdict": "PASS"} for i in range(30)]
    b = [{"cluster": f"C{i}", "verdict": "PASS" if i % 2 else "FAIL"} for i in range(30)]
    d = paired_difference(a, b, n=500)
    assert d["diff"] == pytest.approx(0.5) and d["ci95"][0] > 0
    rep = report([{"sub_axis": "A03.S04", "axis": "A03", "cluster": "X", "verdict": "FAIL"}])
    assert rep["critical"]["A03.S04"]["failures"] == 1


def test_release_is_immutable_and_verified(tmp_path):
    (tmp_path / "d.jsonl").write_text("{}")
    build_manifest(tmp_path, "0.1.0", {"spec": "x"})
    assert verify_manifest(tmp_path) == []
    with pytest.raises(FileExistsError):
        build_manifest(tmp_path, "0.1.1", {})
    (tmp_path / "d.jsonl").write_text('{"changed": 1}')
    assert verify_manifest(tmp_path) == ["changed or missing: d.jsonl"]


def test_leakage_flags_near_duplicate_across_splits():
    from types import SimpleNamespace as N
    ev = lambda txt: [N(type="customer_speech", reference_text=txt, raw_text=None, tool_name=None)]
    t1 = N(trace_id="T1", family_id="F1", scenario_id="S", terminal_state="done", events=ev("मेरी बुकिंग कैंसल कर दीजिए प्लीज़ आज ही"))
    t2 = N(trace_id="T2", family_id="F2", scenario_id="S", terminal_state="done", events=ev("मेरी बुकिंग कैंसल कर दीजिए प्लीज़ आज ही"))
    assert leakage([t1, t2], {"T1": "dev", "T2": "test"})[0]["jaccard"] == 1.0
