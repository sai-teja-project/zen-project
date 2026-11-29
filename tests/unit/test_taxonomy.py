from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
from zen.registries.taxonomy import import_taxonomy, load_taxonomy

XLSX = ROOT / "Zen eval axes.xlsx"


@pytest.fixture(scope="module")
def tax():
    return import_taxonomy(XLSX)


def test_hierarchy_counts(tax):
    assert [a.id for a in tax.axes] == [f"A{n:02d}" for n in range(1, 11)]
    assert len(tax.sub_axes()) == 35  # 3+4+6+3+7+2+6+2+1+1
    assert len(tax.variants()) == 286


def test_ids_are_unique_and_stable(tax):
    ids = [v.id for v in tax.variants()]
    assert len(ids) == len(set(ids))
    again = import_taxonomy(XLSX)
    assert ids == [v.id for v in again.variants()]


def test_source_text_preserved_verbatim(tax):
    v = tax.variant("A04.S03.V01")
    assert v.name == "Tool Timeout" and v.source_text.startswith("1. Tool Timeout")
    assert tax.variant("A04.S01.V07").name == "Numerical Transcription Errors"
    assert tax.sub_axis("A06.S02").name.strip() == "Interruption Recovery"


def test_definitions_kept(tax):
    assert tax.sub_axis("A04.S01").definition.startswith("Ability of the LLM")


def test_creativity_has_no_variants_and_is_unscored(tax):
    assert tax.axis("A10").name == "Creativity"
    assert tax.sub_axis("A10.S01").variants == []


def test_mojibake_cleaned(tax):
    v = tax.variant("A09.S01.V06")
    assert "â_x0080" not in v.source_text and "—" in v.source_text


def test_saved_registry_matches_source():
    saved = load_taxonomy(with_rubrics=False)
    assert len(saved.variants()) == 286
