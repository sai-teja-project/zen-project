"""test-env/1b (owner 2026-11-30): fail visibly when the private data exists on this machine but is not linked into this checkout.
On a machine with no private data at all (an export clone) the test skips and says why."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "scripts"))
from link_private_data import SOURCES, missing  # noqa: E402


def test_private_data_is_linked():
    if not any(s.is_dir() for s in SOURCES):
        pytest.skip("no private data on this machine (~/zen_private_prod/repo_local, ~/zen_private_data/repo_local)")
    m = missing(ROOT)
    assert not m, f"private data not linked ({len(m)} paths: {', '.join(m)}); run: python scripts/link_private_data.py"
