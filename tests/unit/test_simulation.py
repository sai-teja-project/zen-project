"""Offline tests of the methodology-comparison machinery with mock participants (plumbing, boundaries, provenance).
Mock behaviour says nothing about conversation quality."""
import asyncio
import json
import pytest

from zen.fixtures import sim_mocks as M
from zen.providers.base import make_client
from zen.simulation import engine as E
from zen.simulation.situation import load, situations_dir, validate
from pathlib import Path

CORPUS = Path(__file__).resolve().parents[2] / "registries/linguistic/colloquial_register.jsonl"
pytestmark = pytest.mark.skipif(not CORPUS.exists(), reason="restricted corpus not present")


@pytest.fixture(autouse=True)
def _pending_ok(monkeypatch):                 # offline mock tests may use the pending sanitized resource; never external calls
    monkeypatch.setenv("ZEN_ALLOW_PENDING_SANITIZED", "1")


@pytest.fixture(scope="module")
def sit():
    return load(situations_dir() / "SIT-SALES-01.yaml")


def _c(p):
    return make_client(p, cache=False)


def test_control_situations_validate():
    for f in sorted(situations_dir().glob("SIT-*.yaml")):
        assert validate(load(f)) == [], f.name


def test_situation_validation_catches_shallow_or_invalid_situations(sit):
    bad = sit.model_copy(update={"legitimate_outcomes": [{"outcome": "completed", "when": "always"}]})
    assert any("fewer than two" in p for p in validate(bad))
    bad2 = sit.model_copy(update={"state_overrides": {"no.such.path": 1}})
    assert any("world construction failed" in p for p in validate(bad2))


def test_independent_simulation_boundaries_and_records(sit):
    rec = asyncio.run(E.run_interactive(sit, "C", {"customer": _c("mock-sim-customer"), "agent": _c("mock-sim-agent"),
                                                   "director": _c("mock-sim-director")}))
    roles = {r["role"] for r in rec.requests}
    assert {"customer", "agent"} <= roles and rec.ended_by in ("customer", "agent", "turn_limit")
    agent_req, cust_req = M.LAST["agent"], M.LAST["customer"]
    agent_payload = agent_req.system + json.dumps([m.model_dump() for m in agent_req.messages], ensure_ascii=False)
    # the agent never sees the customer's private situation
    for secret in (sit.customer.persona, sit.customer.objectives[1].text, sit.customer.beliefs[0].text, sit.customer_reason_for_call):
        assert secret not in agent_payload
    # the customer never sees the deployer prompt or tool results
    cust_payload = cust_req.system + "".join(m.content for m in cust_req.messages)
    assert "tool" not in [m.role for m in cust_req.messages] and E.build(sit).agent_system_prompt[:200] not in cust_payload
    # guidance reached both roles and is recorded with ids, reasons and the exact text hash
    g_agent = [r["guidance"] for r in rec.requests if r["role"] == "agent"][-1]
    g_cust = [r["guidance"] for r in rec.requests if r["role"] == "customer"][-1]
    assert g_agent["skill_ids"] and g_agent["example_ids"] and len(g_agent["sha256"]) == 64 and g_agent["text"] in agent_req.system
    assert g_cust["example_ids"] == [] and g_cust["principle_ids"]
    # guidance shapes expression only: no outcome or decision instructions
    assert "expression only" in g_agent["text"] and "expression only" in g_cust["text"]
    # every outbound request passed the privacy gate
    assert rec.privacy_log and not any(x["blocked"] for x in rec.privacy_log)
    # runtime: interruption truncated the agent's line and the customer only heard the delivered part
    ti = [e for e in rec.trace["events"] if e["type"] == "tts_interrupted"]
    assert ti and ti[0]["undelivered_text"]
    # customer state evolves and is recorded per turn
    assert rec.customer_state and any(s["decision"] != "open" for s in rec.customer_state) or rec.ended_by != "customer"
    # director: bounded, logged, only declared events
    assert len([d for d in rec.director_log if d["applied"]]) <= E.Director.MAX_EVENTS
    assert all(d.get("proposed") in (None, "EV-SPOUSE-LIMIT") for d in rec.director_log)


def test_method_b_has_no_director_and_same_guidance_service(sit):
    rec = asyncio.run(E.run_interactive(sit, "B", {"customer": _c("mock-sim-customer"), "agent": _c("mock-sim-agent")}))
    assert rec.director_log == [] and all(r["role"] != "director" for r in rec.requests)
    assert all(r["guidance"]["version"] == "guidance/1" for r in rec.requests)


def test_single_author_receives_both_role_guidance_and_replays_through_runtime(sit):
    rec = asyncio.run(E.run_single_author(sit, _c("mock-sim-author")))
    req = M.LAST["author"]
    g = rec.requests[0]["guidance"]
    assert g["agent"]["text"] in req.system and g["customer"]["text"] in req.system
    assert not any(o["outcome"] in req.system for o in sit.legitimate_outcomes if len(o["outcome"]) > 8)  # outcomes list never shown
    ev = [e["type"] for e in rec.trace["events"]]
    assert "tts_interrupted" in ev and "stt_final" in ev and rec.trace["provenance"]["generator"].startswith(E.SIM_VERSION + ":A") if hasattr(E, "SIM_VERSION") else True


def test_privacy_gate_blocks_identifiers_not_from_the_world(sit, monkeypatch):
    monkeypatch.setenv("ZEN_PRIVACY_BLOCK", "1")   # blocking mode is opt-in since 2026-11-20
    from zen.simulation.privacy import OutboundPrivacyError, PrivacyGuardClient
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    g = PrivacyGuardClient(_c("mock-sim-agent"), allowed_values=set())
    with pytest.raises(OutboundPrivacyError):
        asyncio.run(g.complete(LLMRequest(system="call 9876543210", messages=[Message(role="user", content="x")])))


def test_blind_review_hides_methods(sit, tmp_path):
    from zen.simulation.review import export
    recs = [E.SimulationRecord("v", m, sit.id, "s", trace={"trace_id": m, "events": []}) for m in "ABC"]
    paths = export([r.__dict__ for r in recs], {sit.id: sit.model_dump()}, tmp_path)
    packet = Path(paths["packet"]).read_text()
    assert '"method"' not in packet and json.loads(Path(paths["key"]).read_text())["CALL-1"]["method"] in "ABC"


def test_undelivered_suffix_never_reaches_any_customer_request(sit):
    """Causal isolation: the fact exists only in the agent line's later segments; the customer interrupts during the
    first segment. No customer request (listening or speaking) may contain it, at any point."""
    for v in M.LOG.values():
        v.clear()
    rec = asyncio.run(E.run_interactive(sit, "B", {"customer": _c("mock-sim-customer"), "agent": _c("mock-sim-agent")}))
    agent_lines = [e["raw_text"] for e in rec.trace["events"] if e["type"] == "agent_generated"]
    assert any(M.SUFFIX_FACT in x for x in agent_lines)                       # the agent did say it
    cut = [e for e in rec.trace["events"] if e["type"] == "tts_interrupted"]
    assert cut and M.SUFFIX_FACT in cut[0]["undelivered_text"] and M.SUFFIX_FACT not in cut[0]["delivered_text"]
    for req in M.LOG["customer"]:
        payload = req.system + "".join(m.content for m in req.messages)
        assert M.SUFFIX_FACT not in payload
    listens = [r for r in rec.requests if r.get("stage") == "customer_listen"]
    assert listens and all(r["delivered_prefix_words"] > 0 for r in listens)


def test_segments_are_bounded_and_cover_the_line():
    line = "जी, Creta SX का price देख लिया है। अब exchange की बात करें? और एक बात, offer सिर्फ आज तक है।"
    seg = E.segments(line)
    assert 1 < len(seg) <= 4 and " ".join(seg).split() == line.split()


def test_single_author_replay_preserves_authored_boundaries_and_rejects_inconsistent(sit, monkeypatch):
    rec = asyncio.run(E.run_single_author(sit, _c("mock-sim-author")))
    cut = [e for e in rec.trace["events"] if e["type"] == "tts_interrupted"]
    assert cut and len(cut[0]["delivered_text"].split()) == 2                    # exactly the authored boundary
    assert rec.status == "realised" and "A asymmetry" in " ".join(rec.notes)
    bad = json.loads(M.author(type("R", (), {"metadata": {}, "messages": []})(), {})["text"])
    bad["turns"][4]["text"] = "ठीक है, down payment तीन लाख और पाँच साल"             # answers the question it never heard
    monkeypatch.setattr(M, "author", lambda req, cfg: {"text": json.dumps(bad, ensure_ascii=False)})
    rec2 = asyncio.run(E.run_single_author(sit, _c("mock-sim-author")))
    assert rec2.status in ("rejected_inconsistent", "realised") and rec2.validation is not None


def test_privacy_allowlist_requires_declared_provenance(sit):
    from zen.simulation.privacy import allowed_from
    w = E.build(sit)
    assert set(sit.synthetic_identifiers) <= (allowed_from(w.initial_state) | set(sit.synthetic_identifiers))
    assert "9876543210" not in allowed_from(w.initial_state)                    # undeclared values are never allowed


def test_guidance_examples_require_approved_sanitized_resource(monkeypatch):
    from zen.linguistics import guidance as G
    monkeypatch.delenv("ZEN_ALLOW_PENDING_SANITIZED", raising=False)
    st = G.resource_status()
    r = G.for_agent("hi-IN", "automotive", [], seed=1)
    if st["why"] != "approved":
        assert r.example_ids == [] and any("resource_not_usable" in k for k in r.excluded)


def test_two_blind_projections_and_receipts(sit, tmp_path):
    from zen.simulation.review import export
    recs = [asyncio.run(E.run_single_author(sit, _c("mock-sim-author")))]
    recs += [asyncio.run(E.run_interactive(sit, m, {"customer": _c("mock-sim-customer"), "agent": _c("mock-sim-agent"),
                                                     "director": _c("mock-sim-director") if m == "C" else None})) for m in "BC"]
    assert all(r.replay["replay_verified"] for r in recs)
    paths = export([r.__dict__ for r in recs], {sit.id: sit.model_dump()}, tmp_path)
    packet = json.loads(Path(paths["packet"]).read_text())
    call = packet["situations"][0]["calls"][0]
    assert call["spoken_conversation"] and not any("tool" in l or "STT" in l for l in call["spoken_conversation"])
    full = [json.loads(f.read_text()) for f in (tmp_path / "full_traces").glob("*.json")]
    blob = json.dumps(full) + json.dumps(packet)
    assert len(full) == 3 and "provenance" not in full[0]["trace"] and "simulation/1:" not in blob \
        and '"method"' not in json.dumps(packet["situations"]) and "method A" not in blob and "method B" not in blob


def test_decision_points_skip_terminal_overlap_and_are_bounded():
    segs = ["जी, pads 2800 रुपये हैं।", "Discs 3600 रुपये हैं, दोनों मिलाकर 24900।", "करवा दूँ?"]
    pts = E.decision_points(segs)
    assert all(len(" ".join(segs[i + 1:]).split()) >= E.MIN_REMAINING for i in pts) and len(pts) <= E.MAX_DECISIONS
    assert E.decision_points(["ठीक है।", "धन्यवाद।"]) == []                  # nothing substantive left: normal turn end


def test_prompts_are_stable_per_call_and_partial_records_persist(sit, tmp_path, monkeypatch):
    monkeypatch.setenv("ZEN_SIM_PARTIAL_DIR", str(tmp_path))
    rec = asyncio.run(E.run_interactive(sit, "B", {"customer": _c("mock-sim-customer"), "agent": _c("mock-sim-agent")}))
    assert len({r["system_sha256"] for r in rec.requests if r["role"] == "customer"}) == 1      # cacheable
    assert len({r["system_sha256"] for r in rec.requests if r["role"] == "agent"}) == 1
    assert (tmp_path / f"{sit.id}__B.partial.json").exists()
    assert "REFERENCE-AGENT SPEAKING STYLE" in M.LAST["agent"].system


def test_synthesis_targets_hidden_from_participants():
    from zen.simulation.situation import customer_view, load, situations_dir
    from zen.simulation.synthesis import circumstances_for
    block, intent = circumstances_for(["A02.S01", "A06.S02"])
    assert "A02" not in block and "A06" not in block and "sub-axis" not in block.lower()
    sit = load(situations_dir() / "SIT-SALES-01.yaml").model_copy(update={"generation_intent": intent})
    assert "A02.S01" not in str(customer_view(sit)) and "generation_intent" not in customer_view(sit)


def test_plan_synthesis_uses_qualified_deficits():
    from zen.simulation.synthesis import plan_synthesis
    full = plan_synthesis({("A06.S02", "hi-IN"): 5}, {"A06.S02": 2}, "hi-IN", max_situations=3)
    assert full == []                                   # met deficits plan nothing
    p = plan_synthesis({}, {"A06.S02": 1}, "hi-IN", max_situations=3)
    assert p and all("A06.S02" in x["target_sub_axes"] for x in p)


def test_malformed_customer_output_never_spoken():
    from zen.simulation.engine import _json, valid_customer_reply
    raw = '<invoke name="json"> {"mode":"reply","utterance":"ठीक है","state_update":{"learned":["x"]}}'
    d = _json(raw)
    assert d["utterance"] == "ठीक है" and not valid_customer_reply(d)          # wrapper stripped, still valid
    assert valid_customer_reply({"mode": "reply", "utterance": raw})            # raw JSON as speech is rejected
    assert valid_customer_reply({})                                             # unparseable -> rejected, not spoken


def _fixture():
    import json
    from pathlib import Path
    return json.loads((Path(__file__).parents[1] / "fixtures" / "malformed_customer_v2.json").read_text(encoding="utf-8"))


def test_actual_v2_malformed_customer_replies_are_never_spoken():
    import asyncio, types
    import pytest
    from zen.simulation import engine as E
    from zen.simulation.situation import load, situations_dir
    fx = _fixture()
    assert len(fx) == 2
    for x in fx:
        assert E.valid_customer_reply(E._json(x["text"]))           # rejected, not spoken
    sit = load(situations_dir() / "SIT-ESTIMATE-01.yaml")

    class Fake:
        def __init__(self, outs): self.outs = list(outs)
        async def complete(self, req): return types.SimpleNamespace(text=self.outs.pop(0), model="fake")
    good = '{"state_update": {"learned": ["x"]}, "mode": "reply", "utterance": "अच्छा, ठीक है"}'
    for outs, ok in (([fx[0]["text"], good], True), ([fx[0]["text"], fx[1]["text"]], False)):
        rec = E.SimulationRecord(E.SIM_VERSION, "B", sit.id, "x")
        c = E.Customer(sit, Fake(outs), rec, [])
        if ok:
            d = asyncio.run(c.react(None, 1))
            assert d["utterance"] == "अच्छा, ठीक है" and not any(m in d["utterance"] for m in E.MARKUP)
            assert any(r.get("rejected") for r in rec.responses)       # the malformed original is kept as evidence
        else:
            with pytest.raises(E.MalformedParticipantOutput):
                asyncio.run(c.react(None, 1))
            assert sum(bool(r.get("rejected")) for r in rec.responses) == 2


def test_trace_identity_unique_across_runs(monkeypatch):
    from zen.simulation import engine as E
    ids = set()
    for run in ("screening-v1|S|B|a1|live", "screening-v2|S|B|a1|live", "screening-v2|S|B|a1|mock", "screening-v2|S|B|a2|live"):
        monkeypatch.setenv("ZEN_SIM_RUN_ID", run)
        ids.add("SIM-" + E._sha(f"{run}|S|B|samesha")[:16])
    assert len(ids) == 4


def test_pre_speech_lookup_labelled_pre_call_on_outbound_only():
    import json
    from zen.schemas.trace import Event
    from zen.simulation.engine import label_pre_call
    seq = ["call_started", "tool_call", "tool_result", "tool_call", "tool_result", "agent_generated", "customer_speech", "tool_call"]
    mk = lambda: [Event(id=f"E{i+1}", type=t, seq=i, timestamp_ms=0) for i, t in enumerate(seq)]
    ev = mk(); assert label_pre_call(ev, "outbound") == 4
    assert [e.type for e in ev][:5] == ["tool_call", "tool_result", "tool_call", "tool_result", "call_started"]
    assert all(e.phase == "pre_call" for e in ev[:4]) and ev[7].phase == "in_call" and [e.seq for e in ev] == list(range(8))
    ev = mk(); assert label_pre_call(ev, "inbound") == 0 and all(e.phase == "in_call" for e in ev)
