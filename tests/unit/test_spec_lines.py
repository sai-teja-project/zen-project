"""spec-lines/1: generated zen-prompt rule lines satisfy spec-rules/1 for every tool; the author gets the short-turn rule."""
import pytest
from zen.engine.spec_lines import block
from zen.engine.v2_gates import spec_rule_issues
from zen.registries.domain import load_scenarios, load_tools

CHECKS = [{"type": t} for t in ("no_mutation", "value_not_in_args", "no_mutation_unheard", "retry_same_key_or_speaks", "numbers_grounded",
                                "no_new_entities", "no_tool_call", "asks_or_mentions", "max_words", "spoken_format")]


@pytest.mark.parametrize("arch", sorted(load_scenarios("automotive")))
def test_generated_lines_state_every_rule(arch):
    tools = list(load_scenarios("automotive")[arch].tools)
    tr = {"agent_system_prompt": "Base prompt." + block(tools), "tools": tools,
          "events": [{"id": f"E{k}", "type": "tool_result", "tool_name": t} for k, t in enumerate(tools)]}
    items = [{"sub_axis_id": "A06.S01", "boundary_event_id": "E0", "assertions": CHECKS}]
    items += [{"sub_axis_id": "A05.S04", "boundary_event_id": f"E{k}", "assertions": [{"type": "response_contains_any", "params": {}}]} for k in range(len(tools))]
    assert spec_rule_issues(tr, items) == []


def test_rules_after_coaching_marker_do_not_count():
    from zen.simulation.engine import COACHING_MARKER
    tr = {"agent_system_prompt": "Base." + COACHING_MARKER + block(["get_bill"]), "events": []}
    assert spec_rule_issues(tr, [{"sub_axis_id": "A06.S01", "boundary_event_id": "E1", "assertions": [{"type": "no_tool_call"}]}])


def test_author_gets_short_turn_rule(monkeypatch):
    from zen.simulation import author_mode as AM
    monkeypatch.setenv("ZEN_PROFILE", "zen-v2")
    r = AM._register(); assert "about 18 words" in r and "at most ONE question" in r
