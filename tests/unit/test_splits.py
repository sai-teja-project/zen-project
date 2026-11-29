import pytest
from zen.data.splits import LeakageError, check, split_of


def test_split_is_deterministic_and_family_level():
    assert split_of("SIT-ABC") == split_of("SIT-ABC")
    fams = [f"SIT-{i}" for i in range(2000)]
    share = sum(split_of(f) == "benchmark" for f in fams) / len(fams)
    assert 0.45 < share < 0.55


def test_training_record_from_benchmark_family_fails_closed():
    bench = next(f"F{i}" for i in range(1000) if split_of(f"F{i}") == "benchmark")
    train = next(f"F{i}" for i in range(1000) if split_of(f"F{i}") == "train")
    check([{"kind": "benchmark_item", "family_id": bench}, {"kind": "sft_example", "family_id": train}])
    with pytest.raises(LeakageError):
        check([{"kind": "sft_example", "family_id": bench}])
    with pytest.raises(LeakageError):
        check([{"kind": "candidate_evaluation", "family_id": train}])
