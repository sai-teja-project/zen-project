"""Hydrogen is caller-only; the judge family never writes agent turns."""
import pytest
from zen.providers.base import ProviderConfigError
from zen.providers.hygiene import check_family_separation, check_role


@pytest.mark.parametrize("role", ["author", "agent", "judge", "director", "situation"])
def test_hydrogen_never_outside_caller(role):
    with pytest.raises(ProviderConfigError):
        check_role("litellm-gemini-4-hydrogen", role)


def test_hydrogen_as_caller_and_others_unaffected():
    check_role("litellm-gemini-4-hydrogen", "caller"); check_role("litellm-gemini-3.7-flash", "judge")


def test_judge_family_differs_from_agent_turn_writer():
    assert check_family_separation({"author": "litellm-sonnet", "judge": "litellm-gemini-3.7-flash"}) == []
    assert check_family_separation({"agent": "litellm-gemini-3.7-flash", "judge": "litellm-gemini-3.7-flash"})
