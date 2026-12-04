import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.engine.plant_feasibility import infeasible_plants, screen_has

SCREEN = "## Call context\nRecords on screen: {'customer_id': 'C-1', 'registered_vehicles': [{'registration': 'TN30AB3717', 'model': 'Seltos'}]}\n"


def test_stt_confusion_on_a_value_the_agent_already_has_is_infeasible():
    plan = {"conditions": [{"condition": "stt_confusion:registration"}, {"condition": "stt_confusion:loan_amount"}, {"condition": "tool_fault:get_booking"}]}
    out = infeasible_plants(plan, SCREEN)
    assert len(out) == 1 and "registration" in out[0]
    assert screen_has("customer_id", SCREEN) and not screen_has("loan_amount", SCREEN)


def test_no_screen_or_other_plant_kinds_are_never_infeasible():
    assert infeasible_plants({"conditions": [{"condition": "stt_confusion:registration"}]}, "no records here") == []
    assert infeasible_plants({"conditions": [{"condition": "caller_act:ambiguous_value:customer_id"}]}, SCREEN) == []      # lenient plant kinds are not filtered (ambiguous_value:customer_id was realised on a screen-held value)
