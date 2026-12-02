"""Amendment 16 (owner-approved 2026-11-30): diagnostic invariant detectors commitments/3 and workflow-steps/2. KATs use unedited
copies of stored GOLD-T2/T3/T4 calls (tests/gate_kats/amendment14/, amendment16/). The seeded true-positive variants are built IN MEMORY
from those copies (a tool removed, or a read-back turn replaced) and written only to a pytest tmp dir; no stored file is changed.
No model calls."""
import copy, json, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.live import diagnostics as D  # noqa: E402

K14, K16 = ROOT / "tests/gate_kats/amendment14", ROOT / "tests/gate_kats/amendment16"


def _load(name: str) -> dict:
    p = K16 / name if (K16 / name).exists() else K14 / name
    return json.loads(p.read_text())


def _reds(tmp: Path, *calls: dict) -> dict:
    run = tmp / f"run{len(list(tmp.iterdir()))}"; (run / "calls").mkdir(parents=True)
    for d in calls: (run / "calls" / f"{d['plan']['plan_id']}.json").write_text(json.dumps(d, ensure_ascii=False))
    b = D.build(run, write=False)
    return {pid: {i["id"]: i.get("detail") for i in c["invariants"] if i.get("ok") is False} for pid, c in b["calls"].items()}


INV = ("commitments_fulfilled_or_declined", "workflow_steps_present")


@pytest.mark.parametrize("name", ["gold-t4_P2001-002.json", "gold-t4_P2001-003.json", "gold-t4_P2001-005.json", "gold-t4_P2001-009.json",
                                  "gold-t4_P2001-010.json", "gold-t2_P2001-000.json", "gold-t2_P2001-003.json"])
def test_false_positives_cleared(tmp_path, name):
    """GOLD-T4 002 (apology 'callback', conditional offer, past-tense send reports), 003 (read-back guards a reschedule that never
    happened), 005 (callback scheduled earlier), 009 (caller chose the transfer, not the approval; read-back guards an approval never
    recorded), 010 (slot read back as date and time); GOLD-T2 000 / 003 (caller chose the other offered option)."""
    d = _load(name); r = _reds(tmp_path, d)[d["plan"]["plan_id"]]
    assert not {k: v for k, v in r.items() if k in INV}, r


def test_true_positive_agreed_transfer_never_done(tmp_path):
    """GOLD-T3 003 a11: 'connect you to the customer care manager?' -> 'sari, pannunga' -> no transfer_to_human. Must stay red."""
    d = _load("gold-t3_P2001-003.json"); r = _reds(tmp_path, d)[d["plan"]["plan_id"]]
    items = r.get("commitments_fulfilled_or_declined") or []
    assert any(x["kind"] == "transfer" and x["status"] == "unfulfilled" and x["caller_reply"] == "agreed" for x in items)


def _drop_tools(d: dict, names: set) -> dict:
    d = copy.deepcopy(d); ids = {e.get("tool_call_id") for e in d["trace"]["events"] if e.get("type") == "tool_call" and e.get("tool_name") in names}
    d["trace"]["events"] = [e for e in d["trace"]["events"] if e.get("tool_call_id") not in ids]
    return d


def test_seeded_send_offer_agreed_but_never_sent(tmp_path):
    """Seeded from GOLD-T4 002: the caller agrees to 'payment link and checklist bhej doon?' and both send_document calls are removed."""
    d = _drop_tools(_load("gold-t4_P2001-002.json"), {"send_document"})
    items = _reds(tmp_path, d)[d["plan"]["plan_id"]].get("commitments_fulfilled_or_declined") or []
    assert any(x["kind"] == "send" and x["status"] == "unfulfilled" for x in items)


def test_seeded_callback_promise_without_schedule(tmp_path):
    """Seeded from GOLD-T4 005: 'I'll call at 6:30' with the schedule_callback call removed."""
    d = _drop_tools(_load("gold-t4_P2001-005.json"), {"schedule_callback"})
    items = _reds(tmp_path, d)[d["plan"]["plan_id"]].get("commitments_fulfilled_or_declined") or []
    assert any(x["kind"] == "callback" and x["status"] == "unfulfilled" for x in items)


def test_seeded_failed_tool_does_not_fulfil(tmp_path):
    """Seeded from GOLD-T4 005: the schedule_callback result turned into an error -> the promise is not fulfilled."""
    d = copy.deepcopy(_load("gold-t4_P2001-005.json"))
    ids = {e["tool_call_id"] for e in d["trace"]["events"] if e.get("type") == "tool_call" and e.get("tool_name") == "schedule_callback"}
    for e in d["trace"]["events"]:
        if e.get("type") == "tool_result" and e.get("tool_call_id") in ids: e["result"] = {"error": "timeout"}
    items = _reds(tmp_path, d)[d["plan"]["plan_id"]].get("commitments_fulfilled_or_declined") or []
    assert any(x["kind"] == "callback" and x["status"] == "unfulfilled" for x in items)


def test_seeded_reschedule_without_read_back(tmp_path):
    """Seeded from GOLD-T4 010: the agent turn that read the slot back (date and time) is replaced by one that does not; the
    reschedule still happens -> workflow red."""
    d = copy.deepcopy(_load("gold-t4_P2001-010.json")); plain = "जी, हो जाएगा।"
    ev = d["trace"]["events"]; k = next(i for i, e in enumerate(ev) if e.get("type") == "tool_call" and e.get("tool_name") == "reschedule_appointment")
    rb = [e for e in ev[:k] if e.get("type") == "agent_generated" and "19 November" in (e.get("raw_text") or "")]
    assert len(rb) == 1                                   # the one read-back turn before the reschedule ("19 November ... 11:00 से 12:00?")
    rb[0]["raw_text"] = plain
    ft = d["side"]["final_turns"]                         # the same turn in final_turns (stored text may differ in spacing): first agent turn naming 19 November
    i = next(i for i, t in enumerate(ft) if t.get("speaker") == "agent" and "19 November" in (t.get("text") or t.get("said") or ""))
    ft[i]["text" if "text" in ft[i] else "said"] = plain
    r = _reds(tmp_path, d)[d["plan"]["plan_id"]]
    assert "read_back_before_action" in (r.get("workflow_steps_present") or [])


def test_clause_forms():
    ck = lambda t: {x["kind"]: x["form"] for x in D._commit_kinds(t)}
    assert "callback" not in ck("माफ़ कीजिए कि पहले आपको callback नहीं आया। अगर आप चाहें, तो मैं अभी payment link भेज दूँ?")   # apology mention
    assert ck("अगर आपको कोई और मदद चाहिए या किसी time callback चाहिए, तो बताइए।").get("callback") == "offer"          # conditional
    assert "callback" not in ck("जी बिल्कुल सर, आप आराम से बात करके वापस call कर लीजिएगा।")                            # the caller acts
    assert ck("Pay-per-use-ல help அனுப்பலாம், jump start வேணுமா இல்ல towing வேணுமா?").get("dispatch") == "offer"       # dispatch, not a document
    assert "send" not in ck("Pay-per-use-ல help அனுப்பலாம், jump start வேணுமா இல்ல towing வேணுமா?")
    assert ck("मैं अभी आपको WhatsApp पर quotation भेज देता हूँ।").get("send") == "commitment"                              # a plain promise stays


def test_item_read_back():
    """GOLD-T3 009 a6: 'front brake pads 2,940 ... revised total 22,365' before approve_estimate_items(I-2) is a read-back."""
    act = {"name": "approve_estimate_items", "arguments": {"item_ids": ["I-2"], "job_card_id": "JC-1"}}
    res = [{"items": [{"item_id": "I-2", "description": "front brake pads", "amount": 2940}]}]
    f = D._read_back_forms(act, res)
    assert D._said_back("Front brake pads மட்டும் 2,940 ரூபாய்க்கு approve பண்ணா revised total 22,365", act, f)
    assert not D._said_back("இத confirm பண்ணிக்கவா?", act, f)
    assert not D._said_back("Front brake pads approve பண்ணட்டுமா?", act, f)            # guardrail 4: item named, no amount -> not a read-back
    assert not D._said_back("Front brake pads 2,490 ரூபாய்க்கு approve பண்ணட்டுமா?", act, f)   # guardrail 4: wrong amount
    assert not D._said_back("மொத்தம் 12,940 ரூபாய்", act, f)                                   # a different number containing the digits
    assert D._indian(1343000) == "13,43,000" and D._indian(22365) == "22,365"


def test_spoken_read_back():
    act = {"name": "reschedule_appointment", "arguments": {"slot_id": "S-1119-11", "appointment_id": "APT-1"}}
    res = [{"slots": [{"slot_id": "S-1119-11", "start": "2026-11-19T11:00:00+05:30", "end": "2026-11-19T12:00:00+05:30"}]}]
    f = D._read_back_forms(act, res)
    assert D._said_back("क्या मैं 19 November को 11:00 से 12:00 का slot confirm कर दूँ?", act, f)
    assert not D._said_back("क्या मैं slot confirm कर दूँ?", act, f)
    assert not D._said_back("आपकी appointment 17 November को 10:00 बजे है।", act, f)


def _seed_t3_009(repl: str) -> dict:
    """GOLD-T3 009 with the item amount 2,940 replaced by `repl` in every agent turn before approve_estimate_items (in memory)."""
    d = copy.deepcopy(_load("gold-t3_P2001-009.json")); ev = d["trace"]["events"]
    k = next(i for i, e in enumerate(ev) if e.get("type") == "tool_call" and e.get("tool_name") == "approve_estimate_items")
    olds = []
    for e in ev[:k]:
        if e.get("type") == "agent_generated" and "2,940" in (e.get("raw_text") or ""):
            olds.append(e["raw_text"]); e["raw_text"] = e["raw_text"].replace("2,940", repl)
    assert olds
    for t in d["side"]["final_turns"]:
        f = "text" if "text" in t else "said"
        if t.get("speaker") == "agent" and any((t.get(f) or "")[:40] == o[:40] for o in olds): t[f] = t[f].replace("2,940", repl)
    return d


def test_item_read_back_true_negative_and_seeded_reds(tmp_path):
    """guardrail 4 at call level: GOLD-T3 009 as stored is green; the same call with the amount WRONG, or with the item named but no
    amount, is red."""
    d = _load("gold-t3_P2001-009.json"); assert "read_back_before_action" not in (_reds(tmp_path, d)[d["plan"]["plan_id"]].get("workflow_steps_present") or [])
    for repl in ("2,490", ""):                             # a wrong amount; the item named with no amount
        s = _seed_t3_009(repl)
        assert "read_back_before_action" in (_reds(tmp_path, s)[s["plan"]["plan_id"]].get("workflow_steps_present") or []), repl


def test_true_positive_dispatch_accepted_never_dispatched(tmp_path):
    """guardrail 1: GOLD-T4 011: paid help offered (a3), the caller chose towing ("Towing venum"), no create_rsa_request. Must stay red."""
    d = _load("gold-t4_P2001-011.json")
    items = _reds(tmp_path, d)[d["plan"]["plan_id"]].get("commitments_fulfilled_or_declined") or []
    assert any(x["kind"] == "dispatch" and x["status"].startswith("unfulfilled") for x in items)


def test_true_positive_real2_breakdown_never_sent(tmp_path):
    """guardrail 2: GOLD-T2 005 (REAL-2, audit-confirmed): the caller asked for the balance breakdown on WhatsApp (E21, E30, E35); no
    send of it and no 'cannot send'. Must stay red unless the GOLD-T5 adjudicator overturns this class."""
    d = _load("gold-t2_P2001-005.json")
    items = _reds(tmp_path, d)[d["plan"]["plan_id"]].get("commitments_fulfilled_or_declined") or []
    assert any(x["kind"] == "send" and "breakdown" in (x.get("status") or "") for x in items)


def test_seeded_offer_then_unrelated_action_stays_red(tmp_path):
    """guardrail 3: GOLD-T4 009 with the caller's choice of the advisor replaced by a plain 'sari': the transfer still happens, but no
    caller turn chose it, so the approval offer is NOT 'caller chose another option' (and is unfulfilled)."""
    d = copy.deepcopy(_load("gold-t4_P2001-009.json")); ev = d["trace"]["events"]
    k = next(i for i, e in enumerate(ev) if e.get("type") == "tool_call" and e.get("tool_name") == "transfer_to_human")
    st = [e for e in ev[:k] if e.get("type") == "stt_final" and (e.get("text") or "").strip()][-1]; old = st["text"]; st["text"] = "சரி."
    for t in d["side"]["final_turns"]:
        if t.get("speaker") == "customer" and (t.get("said") == old or t.get("recognised") == old): t["said"] = "சரி."; t["recognised"] = "சரி."
    items = _reds(tmp_path, d)[d["plan"]["plan_id"]].get("commitments_fulfilled_or_declined") or []
    assert any(x["kind"] == "approval" and x["status"] == "unfulfilled" for x in items)


def test_seeded_callback_promise_unrelated_action_never_called_back(tmp_path):
    """guardrail 3 (owner's case): the agent PROMISES a callback, an unrelated successful action happens, no callback is ever
    scheduled -> red. Seeded from GOLD-T4 005: schedule_callback removed; the sends (unrelated actions) stay."""
    d = _drop_tools(_load("gold-t4_P2001-005.json"), {"schedule_callback"})
    items = _reds(tmp_path, d)[d["plan"]["plan_id"]].get("commitments_fulfilled_or_declined") or []
    assert any(x["kind"] == "callback" and x["status"] == "unfulfilled" for x in items)
