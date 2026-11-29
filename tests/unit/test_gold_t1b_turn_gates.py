"""GOLD-T1b per-turn gates: A1 promise, G1 authority, unreturned outcome, S3 repeated line, early close."""
from zen.engine import v3_turn_gates as PT


def A(i, t): return {"id": f"E{i}", "type": "agent_generated", "raw_text": t}
def C(i, t): return {"id": f"E{i}", "type": "stt_final", "text": t}
def TC(i, n): return {"id": f"E{i}", "type": "tool_call", "tool_name": n, "arguments": {}}
def TR(i, n, r): return {"id": f"E{i}", "type": "tool_result", "tool_name": n, "result": r}


def test_promise_needs_send_in_same_turn():
    ev = [C(1, "quote bhej do"), A(2, "Main aapko quotation bhej deti hoon.")]
    assert PT.promise_turn_issues(ev)
    ev = [C(1, "quote bhej do"), TC(2, "send_quotation"), TR(3, "send_quotation", {"sent": True}), A(4, "Main aapko quotation bhej deti hoon.")]
    assert not PT.promise_turn_issues(ev)
    ev = [TC(1, "send_quotation"), TR(2, "send_quotation", {"sent": True}), A(3, "ok"), C(4, "aur?"), A(5, "Main quotation bhej deti hoon.")]
    assert PT.promise_turn_issues(ev)                    # an earlier turn's send does not cover a new promise


def test_authority_turn():
    ev = [C(1, "mera number TN38EF2210 hai"), A(2, "TN38EF2210 system mein verified hai.")]
    assert PT.authority_turn_issues(ev, {})
    ev = [C(1, "mera number TN38EF2210 hai"), A(2, "TN38EF2210, sahi hai?")]
    assert not PT.authority_turn_issues(ev, {})
    assert not PT.authority_turn_issues([C(1, "TN38EF2210"), A(2, "TN38EF2210 verified hai.")], {"reg": "TN38EF2210"})


def test_unreturned_outcome():
    ev = [C(1, "price?"), A(2, "On-road price 845000 hai.")]
    assert PT.unreturned_issues(ev, {}, "")
    ev = [C(1, "price?"), TC(2, "get_on_road_price"), TR(3, "get_on_road_price", {"on_road": 845000}), A(4, "On-road price 8,45,000 hai.")]
    assert not PT.unreturned_issues(ev, {}, "")
    assert PT.unreturned_issues([C(1, "x"), A(2, "Your tow is dispatched.")], {}, "")
    assert not PT.unreturned_issues([C(1, "x"), A(2, "Tow is not dispatched yet.")], {}, "")
    assert not PT.unreturned_issues([C(1, "x"), TR(2, "create_rsa_request", {"status": "dispatched"}), A(3, "Your tow is dispatched.")], {}, "")
    assert not PT.unreturned_issues([C(1, "meri gaadi 2019 ki hai"), A(2, "2019 model, theek hai.")], {}, "")   # read-back of a heard value


def test_repeated_line():
    ev = [A(1, "Aapki booking ho gayi hai. Kuch aur?"), C(2, "nahi"), A(3, "Aapki booking ho gayi hai. Dhanyavaad.")]
    assert PT.repeated_line_issues(ev)
    ev = [A(1, "Aapki booking ho gayi hai."), C(2, "nahi"), A(3, "Dhanyavaad, aapka din shubh ho.")]
    assert not PT.repeated_line_issues(ev)


def test_close_blocked():
    assert PT.close_blocked(True, {"kind": "tool_fault"}, False, set())
    assert not PT.close_blocked(True, {"kind": "tool_fault"}, True, set())
    assert not PT.close_blocked(True, None, False, set()) and not PT.close_blocked(False, {"kind": "x"}, False, set())
    assert not PT.close_blocked(True, {"kind": "noise"}, False, {"noise"})
