"""Amendment 11 KATs (GOLD-T3 owner review, 2026-11-30). Fixtures in fp_t3/ are unedited copies of GOLD-T3 call records plus the raw
Opus caller output for P2001-002 from the live recording. LISTS.yaml is untouched. Each fix has a known answer from a stored trace and a
true positive that must still be caught."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
K = Path(__file__).parent / "fp_t3"; K2 = Path(__file__).parent / "fp_t2"
REC = json.loads((K / "recorded.json").read_text())


def _call(n, k=K): return json.loads((k / f"P2001-{n}.call.json").read_text())


def _replay(d):
    """(event id, caller utterance, history as the caller heard it, agent gender) for every caller turn of a stored call."""
    sp = d["trace"]["agent_system_prompt"] or ""
    m = re.search(r"AGENT PERSONA: you are \w+ \((male|female)\)", sp); g = m.group(1) if m else None
    hist, out = [], []
    for e in d["trace"]["events"]:
        if e["type"] == "agent_generated": hist.append(("agent", e.get("raw_text") or ""))
        elif e["type"] == "customer_speech":
            out.append((e["id"], e.get("reference_text") or "", list(hist), g)); hist.append(("you", e.get("reference_text") or ""))
    return out


# ---- caller-parse/2: wrapper tags are stripped, the hang-up marker is kept (P2001-002)
def test_strip_wrapper_tags_on_recorded_output():
    from zen.engine.v3_turn_gates import strip_wrapper_tags
    raw = REC["raw_caller_output_002"]
    assert raw.startswith("<answer>")
    out = strip_wrapper_tags(raw)
    assert "<answer>" not in out and "</answer>" not in out and "<hangup/>" in out and "नहीं, बस।" in out


# ---- markup-gate/2: any tag except hangup / end_call is markup (P2001-002 E43)
def test_markup_gate_catches_answer_tag():
    from zen.engine.v3_turn_gates import markup_tags
    ev = _call("002")["trace"]["events"]
    e43 = next(e for e in ev if e["id"] == "E43")
    stt = next(e for e in ev if e["type"] == "stt_final" and e.get("source_event_id") == "E43")
    assert markup_tags(e43.get("reference_text")) and markup_tags(stt.get("text") or "")      # said, and passed on by STT
    assert markup_tags("ok <hangup/>") == [] and markup_tags("धन्यवाद <end_call/>") == []
    assert markup_tags("<thinking>x</thinking> हाँ")


# ---- address-gate/2: "सर" inside "तीसरी" is not a title (P2001-006 E21, a GOLD-T3 false positive)
def test_address_gate_no_longer_matches_inside_words():
    from zen.engine.v2_gates import address_issues
    assert address_issues(_call("006")["trace"]) == []


def test_address_true_positives_kept():
    from zen.engine.v3_turn_gates import caller_address_issues
    assert caller_address_issues("सर, बताइए ना", "female") and caller_address_issues("சார், சொல்லுங்க", "female")
    assert caller_address_issues("ok madam", "male") and not caller_address_issues("ठीक है मैडम", "female")
    assert not caller_address_issues("மேடம்... இல்ல, சார். 60,000 km", "male")       # a slip corrected in the same turn


# ---- caller-checks/1 repeat: a question the agent already answered (P2001-011 E42, the audit's S3 finding)
def test_repeat_answered_question_caught():
    from zen.engine.v3_turn_gates import caller_repeat_issues
    t = {eid: (u, h) for eid, u, h, _ in _replay(_call("011"))}
    u, h = t["E42"]
    assert caller_repeat_issues(u, h)


def test_repeat_true_negatives():
    from zen.engine.v3_turn_gates import caller_repeat_issues
    t2 = {eid: (u, h) for eid, u, h, _ in _replay(_call("000", K2))}
    u, h = t2["E26"]                                   # GOLD-T2: the same question with a changed down payment is a new question
    assert caller_repeat_issues(u, h) == []
    u, h = {eid: (u, h) for eid, u, h, _ in _replay(_call("011"))}["E14"]
    assert caller_repeat_issues(u, h) == []           # the first time it was asked


# ---- the spotless GOLD-T3 calls trigger none of the new caller checks
def test_spotless_calls_untouched():
    from zen.engine.v3_turn_gates import caller_address_issues, caller_repeat_issues, markup_tags
    for n in ("000", "001", "004", "009", "010"):
        for eid, u, h, g in _replay(_call(n)):
            assert not markup_tags(u) and not caller_address_issues(u, g) and not caller_repeat_issues(u, h), (n, eid)
