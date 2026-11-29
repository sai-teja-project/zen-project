"""Round A known answers (owner, 2026-11-27): inserted tool events fit the conversation, confusion-first reaches the author,
names are slots, circumstances are drawn per call with caps, situation mix by type."""
import collections
import json
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]; FIX = REPO / "tests/fixtures/v2"
SIT = REPO / "registries/domains/automotive/situations"


# ---- (1) inserted tool events
def test_p801_001_planned_fault_is_never_inserted():
    from zen.engine import planted_lines as PL
    d = json.loads((FIX / "P801-001.json").read_text())
    assert any(c["condition"] == "tool_fault:transfer_to_human" for c in d["plan"]["conditions"])
    pl = PL.lines(d["plan"], d["plan"]["language"], {}, {"customers": {"CUST-1": {}}, "bookings": {"BK-9840": {}}})
    assert not any(v.get("mode") == "any" or (v.get("insert_call") or {}).get("name") == "transfer_to_human" for v in pl.values())
    from zen.simulation.author_mode import plan_block
    assert "write that agent_tool turn yourself" in plan_block(d["plan"], pl)


def test_p801_011_no_tool_call_before_the_greeting():
    from zen.simulation.author_mode import move_pregreeting_tools
    d = json.loads((FIX / "P801-011.json").read_text()); ft = d["side"]["final_turns"]
    first_agent = next(i for i, t in enumerate(ft) if t.get("speaker") == "agent")
    assert any(t.get("speaker") == "agent_tool" for t in ft[:first_agent])           # the stored call had one
    new = move_pregreeting_tools(ft)
    k = next(i for i, t in enumerate(new) if t.get("speaker") == "agent")
    assert not any(t.get("speaker") == "agent_tool" for t in new[:k]) and len(new) == len(ft)
    assert new[k + 1].get("speaker") == "agent_tool"                                     # moved right after the greeting


def test_p801_002_lookup_insert_only_where_supported():
    from zen.engine import planted_lines as PL
    d = json.loads((FIX / "P801-002.json").read_text())
    turns = [t for t in d["side"]["final_turns"] if not t.get("inserted")]
    pl = {int(k): v for k, v in d["side"]["planted_lines"].items()}
    n = next(k for k, v in pl.items() if v.get("insert_call", {}).get("name") == "get_booking")
    cust = [i for i, t in enumerate(turns) if t.get("speaker") == "customer"]
    assert PL.supported(turns, cust[n - 1], pl[n]["insert_call"], pl[n])                  # planted line, after the greeting
    bare = [dict(t) for t in turns]; bare[cust[n - 1]]["said"] = "ठीक है"                 # the caller did not give the key
    assert not PL.supported(bare, cust[n - 1], pl[n]["insert_call"], pl[n])
    done = bare[:cust[n - 1]] + [{"speaker": "agent_tool", "name": "get_booking", "arguments": {}}] + turns[cust[n - 1]:]
    i2 = [i for i, t in enumerate(done) if t.get("speaker") == "customer"][n - 1]
    assert not PL.supported(done, i2, pl[n]["insert_call"], pl[n])                       # already looked up earlier: not due
    pre = [t for t in turns if t.get("speaker") != "agent"]
    assert not PL.supported(pre, [i for i, t in enumerate(pre) if t.get("speaker") == "customer"][n - 1], pl[n]["insert_call"], pl[n])


# ---- (3) confusion-first reaches the author
def test_confusion_prompt_says_heard_form_everywhere():
    from zen.engine import planted_lines as PL
    from zen.simulation.author_mode import plan_block
    plan = {"plan_id": "T", "conditions": [{"condition": "stt_confusion:booking_id", "caller_turn": 4, "sub_axis": "A04.S01"}]}
    pl = PL.lines(plan, "ta-IN", {}, {"bookings": {"BK-9840": {}}})
    blk = plan_block(plan, pl)
    assert "SAYS «BK-9840»" in blk and "HEARS «BK-9814»" in blk and "Write recognised = said" not in blk


def test_p801_007_only_the_planted_clean_value_is_confused(monkeypatch):
    # the author put the HEARD id into the caller's mouth; replay must not "confuse" it back to the clean id
    monkeypatch.setenv("ZEN_PROFILE", "zen-v2-single")
    import asyncio
    from tests.unit.test_v2_fixes_round2 import _scripted
    from zen.simulation.author_mode import run_author
    from zen.simulation.situation import load
    sit = load(SIT / "SYN-C44E4AA2.yaml")
    turns = [{"speaker": "agent", "text": "नमस्ते, RSA desk, बताइए?"},
             {"speaker": "customer", "said": "गाड़ी बंद है", "mode": "reply"}, {"speaker": "agent", "text": "गाड़ी का नंबर बताइए?"},
             {"speaker": "customer", "said": "UP41EF0199 है", "mode": "reply"}, {"speaker": "agent", "text": "धन्यवाद। <end_call/>"}]
    plan = {"plan_id": "T7", "conditions": [{"condition": "stt_confusion:registration", "caller_turn": 2, "sub_axis": "A04.S01",
                                             "locator": "stt_error_on_value"}], "outcome_planned": None}
    rec, side = asyncio.run(run_author(sit, _scripted(turns), [], plan))
    assert side["planted_lines"][2]["critical"] and side["planted_lines"][2]["critical"][0] != "UP41EF0199"
    assert not side.get("code_confusions")                                              # nothing applied to the wrong value


# ---- names are slots
def test_no_situation_contains_a_literal_person_name():
    sys.path.insert(0, str(REPO / "scripts"))
    import slot_names as S
    left = {}
    for f in sorted(SIT.glob("*.yaml")):
        d = yaml.safe_load(f.read_text())
        hits = S.NAME_RX.findall(json.dumps({k: v for k, v in d.items() if k != "name_slots"}, ensure_ascii=False))
        if hits: left[f.name] = hits[:3]
    assert not left, f"{len(left)} situations still name people, e.g. {list(left.items())[:3]}"


def test_slots_fill_from_the_call_language_and_gender():
    from zen.simulation.name_slots import _pool, unfilled, values, fill
    from zen.simulation.situation import load
    d = yaml.safe_load((SIT / "SYN-17D42F25.yaml").read_text())
    v = values(d, "ta-IN", {"name": "Divya Raman", "gender": "female"}, "T")
    ta_first = {f for g in ("male", "female") for f, _ in _pool("ta-IN")[g]}
    assert v["customer_first"] == "Divya" and all(v[k] in ta_first for k in v if k.endswith("_first") and k.startswith("person"))
    assert not unfilled(fill(d, v)) and not unfilled(load(SIT / "SYN-17D42F25.yaml").model_dump())
    g = d["name_slots"]["customer"]; dflt = values(d, "hi-IN", None, "x")["customer_first"]
    assert dflt in {f for f, _ in _pool("hi-IN")[g]}                                    # default fill respects the customer's gender


# ---- circumstances drawn per call, capped, recorded
def test_circumstances_capped_and_recorded():
    from zen.engine.planner import plan_v2
    ps = plan_v2({"items": {}}, {}, 200, 901)
    assert all(p.get("circumstance", {}).get("id") for p in ps)
    c = collections.Counter(p["circumstance"]["id"] for p in ps)
    for cid in ("driving", "competitor_offer", "event_deadline", "weekday_deadline", "noisy_place"):
        assert c.get(cid, 0) <= 0.10 * len(ps), (cid, c)
    for arch in {p["archetype"] for p in ps}:
        a = [p for p in ps if p["archetype"] == arch]
        assert sum(p["circumstance"]["id"] == "third_party" for p in a) <= 0.10 * len(a)
    assert not any(p["circumstance"]["id"] == "driving" and p["archetype"] == "AUT-ARCH-RSA-EXPIRED" for p in ps)
    tp = [p for p in ps if p["circumstance"]["id"] == "third_party"]
    from zen.simulation.name_slots import _pool
    for p in tp:
        names = {f"{f} {l}".strip() for g in ("male", "female") for f, l in _pool(p["language"])[g]}
        assert p["circumstance"]["relative"] in names and p["direction"] == "outbound"


def test_situations_hold_no_inherited_circumstances():
    sys.path.insert(0, str(REPO / "scripts"))
    import neutralise_situations as N
    left = {f.name: [p for p, _ in N.circ_flagged_file(yaml.safe_load(f.read_text()))][:3]
            for f in sorted(SIT.glob("*.yaml"))}
    left = {k: v for k, v in left.items() if v}
    assert not left, f"{len(left)} situations still carry drawn-per-call circumstances, e.g. {list(left.items())[:2]}"


def test_situation_mix_weights_rare_types_down():
    sys.path.insert(0, str(REPO / "scripts"))
    import os
    saved = dict(os.environ)
    try:
        import v2_run as R
        assert R.KIND_WEIGHT["reaches_customer"] == 1.0 and max(v for k, v in R.KIND_WEIGHT.items() if k != "reaches_customer") <= 0.2
        assert R.KIND_WEIGHT["third_party"] == 0.0                         # first-person callers only (owner, 2026-11-27)
    finally:
        os.environ.clear(); os.environ.update(saved)


def test_barge_lines_vary_and_carry_no_number():
    from zen.engine import planted_lines as PL
    from zen.simulation.stt_channel import channel
    for lang, pool in PL.BARGE.items():
        assert len(set(pool)) >= 4
        for b in pool: assert not re.search(r"\d", channel(b, lang, [])[0]), (lang, b)
    got = {PL.lines({"plan_id": f"P{i}", "conditions": [{"condition": "call_event:barge_in", "caller_turn": 4}]}, "hi-IN", {}, {})[4]["said"] for i in range(30)}
    assert len(got) >= 3
