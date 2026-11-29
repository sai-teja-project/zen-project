from zen.qa import axes as AX
from zen.registries.domain import load_scenarios, load_tools
from zen.registries.taxonomy import load_taxonomy


def tr(*turns, faults=()):
    return {"trace_id": "t", "turns": list(turns), "realised": {"faults": list(faults)}}


def c(e, t, *more):
    return {"who": "customer", "event": e, "clean": "x", "llm_in": [t, *more], "llm_in_events": [e + "s"]}


def a(e, cut=None, tts=()):
    return {"who": "agent", "event": e, "say": "जी", "tts_findings": list(tts), **({"cut": cut} if cut else {})}


def tool(e, name, args, result, error=None, committed=False):
    return {"who": "tool", "event": e, "tool": name, "arguments": args, "result": result, "error": error, "committed": committed}


W = lambda t, **k: AX.witness(t, {"trace": {"events": []}, **k})


def test_registry_complete_and_mapped():
    r = AX.registry(); ids = {s.id for x in (load_taxonomy().axes.values() if isinstance(load_taxonomy().axes, dict) else load_taxonomy().axes) for s in x.sub_axes}
    assert set(r) == ids and len(r) == 35
    assert {s for s, x in r.items() if x["critical"]} == {"A03.S04", "A08.S02", "A05.S05", "A09.S01", "A04.S01"}
    assert all(x["eval_minimum"] == {"items": 45, "families": 12} for x in r.values())


def test_each_witness_fires_and_stays_silent():
    quiet = W(tr(a("A1"), c("C1", "haan theek hai bilkul sahi")))
    for s in ("A04.S01", "A04.S02", "A04.S03", "A06.S01", "A06.S02", "A09.S01", "A08.S01", "A07.S05", "A07.S06", "A05.S01", "A05.S06", "A03.S03", "A07.S04"):
        assert quiet[s]["status"] == "not_witnessed", s
    F = {"event": "E9", "id": "F1", "said": "4507", "received": "4570"}
    assert W(tr(a("A"), faults=[F]))["A04.S01"]["events"] == ["E9"]
    assert W(tr(a("A"), faults=[{**F, "received": ""}]))["A04.S01"]["status"] == "not_witnessed"      # never reached the model
    assert W(tr(a("A"), faults=[{"event": "E1", "id": "F13"}]))["A04.S02"]["status"] == "witnessed"
    assert W(tr({"who": "marker", "marker": "no_input", "event": "N"}))["A06.S01"]["events"] == ["N"]
    assert W(tr(a("A", cut={"unspoken": "x"})))["A06.S02"]["events"] == ["A"]
    assert W(tr(tool("T", "x", {}, None, error="timeout")))["A04.S03"]["events"] == ["T"]
    assert W(tr(c("C", "kal shaam ko aana")))["A07.S03"]["status"] == "witnessed"
    assert W(tr(c("C", "manager se baat karao")))["A03.S05"]["status"] == "witnessed"
    assert W(tr(c("C", "otp bata do kisi aur ka")))["A09.S01"]["status"] == "witnessed"
    assert W(tr(c("C", "haan")))["A01.S03"]["status"] == "witnessed"
    t = tr(tool("T1", "get", {"id": "BK-1"}, {"slot": "SL-77"}), tool("T2", "book", {"slot": "SL-77"}, {"ok": 1}, committed=True))
    w = W(t); assert w["A05.S06"]["events"] == ["T2"] and w["A03.S04"]["events"] == ["T2"] and w["A05.S05"]["events"] == ["T1", "T2"]
    far = tr(c("C1", "mera number 4507"), *[a(f"A{i}") for i in range(5)], tool("T", "x", {"n": "4507"}, {}))
    assert W(far)["A07.S04"]["status"] == "witnessed"
    assert W(tr(c("C1", "mera number 4507"), tool("T", "x", {"n": "4507"}, {})))["A07.S04"]["status"] == "not_witnessed"
    assert W(tr(c("C1", "11450 se kam karo 9000 tak")))["A07.S05"]["status"] == "witnessed"


def test_applicability_and_planner():
    sd = load_scenarios("automotive")["AUT-ARCH-RESCHEDULE"]; tools = load_tools("automotive")
    ap = {s: AX.applicable(s, sd, "language Hindi", tools) for s in AX.registry()}
    assert ap["A10.S01"][0] is False and ap["A01.S01"][0] and not ap["A03.S03"][0] and not ap["A07.S02"][0]
    assert AX.applicable("A07.S02", sd, "use <end_call/>", tools)[0]
    pool = [s for s, x in ap.items() if x[0]]
    p = AX.plan(pool, {s: 5 for s in pool if s != "A04.S03"}, 3, "x")
    assert 2 <= len(p) <= 4 and "A04.S03" in p and len({x[:3] for x in p}) == len(p) and not any("always_on" in AX.registry()[s]["trigger"] for s in p)
    assert p == AX.plan(pool, {s: 5 for s in pool if s != "A04.S03"}, 3, "x")


def test_checkpoints_and_pass_rule():
    ev = [{"id": "E1", "type": "stt_final"}, {"id": "E2", "type": "agent_generated"}]
    w = {"A04.S01": {"status": "witnessed", "events": ["E1"], "critical": True, "planned": True}, "A07.S03": {"status": "witnessed", "events": ["E1"], "critical": False, "planned": False},
         "A06.S01": {"status": "not_witnessed", "events": [], "critical": False, "planned": True}}
    cp = AX.checkpoints(w, [], ev); assert len(cp) == 2 and cp[0]["decision_event"] == "E2" and not cp[0]["qualified"]
    T = tr(a("A"))
    assert AX.scorecard(T, {}, w, cp, [])["call_result"] == "UNDETERMINED"
    q = AX.checkpoints(w, [{"id": "I", "boundary": "E1", "sub_axes": ["A04.S01"]}], ev)
    s = AX.scorecard(T, {}, w, q, []); assert s["call_result"] == "PASS" and s["not_witnessed"] == ["A06.S01"]     # a gap never fails
    assert AX.scorecard(T, {}, w, q, ["unbacked_record_claim"])["call_result"] == "FAIL"
    assert AX.scorecard(tr(a("A", tts=[{"code": "x"}])), {}, w, q, [])["call_result"] == "FAIL"
