from zen.engine import correctness1 as C1
from zen.validation.validators import unit_converted

FT = [{"speaker": "agent"}, {"speaker": "customer"}, {"speaker": "agent_tool"}, {"speaker": "customer"}, {"speaker": "agent"}]


def test_s3_on_a_customer_turn_is_dropped_but_an_agent_repeat_stays():
    f = {"1": ["audit repeated_lines (S3): customer repeats the complaint"], "4": ["audit repeated_lines (S3): agent repeats the offer"], "3": ["audit plant_fits_story (P1): leaked text"]}
    out, attr = C1.refine_audit(f, FT)
    assert "1" not in out and "4" in out and "3" in out            # a customer S3 is natural insistence; other customer checks (P1) stay
    assert attr == {"4": "agent", "3": "caller"}


def test_audit_attribution_uses_the_named_turn_not_always_agent():
    assert C1.audit_speaker("3", FT) == "caller" and C1.audit_speaker("2", FT) == "agent" and C1.audit_speaker("_call", FT) == "call" and C1.audit_speaker("99", FT) == "call"


def test_years_to_months_and_lakh_spoken_in_words_are_grounded():             # P2901-009 (c1 and control): 'seven years' -> tenure_months=84
    assert unit_converted("84", "tenure_months", "seven years chahiye") and unit_converted("84", "tenure_months", "मुझे सात साल का लोन चाहिए")
    assert not unit_converted("84", "tenure_months", "eight years chahiye") and not unit_converted("84", "tenure_months", "do saal")
    assert unit_converted("1400000", "loan_amount", "चौदह लाख का लोन") and not unit_converted("1500000", "loan_amount", "चौदह लाख का लोन")


def test_model_year_derived_from_a_spoken_age_is_grounded():                   # control P2901-008: "8 years old" -> year 2018 when now is 2026
    from types import SimpleNamespace
    from zen.validation.validators import derived_year_ok
    t = SimpleNamespace(initial_state={"now": "2026-11-16T13:00:00+05:30"})
    assert derived_year_ok(t, "year", "2018", "gaadi 8 years purani hai") and not derived_year_ok(t, "year", "2019", "gaadi 8 years purani hai")
    assert not derived_year_ok(t, "loan_amount", "2018", "gaadi 8 years purani hai")
