"""Guard: tests must import this checkout's package, not an editable install from another checkout."""
from pathlib import Path

import zen


def test_tests_import_this_checkout():
    assert Path(zen.__file__).resolve().parents[2] == Path(__file__).resolve().parents[1]
