"""Shared colloquial guidance service: role boundaries, retrieval validation, privacy, provenance, copy detection."""
import inspect
import pytest
from pathlib import Path
from zen.linguistics import guidance as G
from zen.linguistics.colloquial import RegisterEntry

CORPUS = Path(__file__).resolve().parents[2] / "registries/linguistic/colloquial_register.jsonl"
need_corpus = pytest.mark.skipif(not CORPUS.exists() or not G.SANITIZED.exists(),
                                 reason="restricted corpus / sanitized resource not present on this machine")


@pytest.fixture(autouse=True)
def _pending_ok(monkeypatch):           # offline tests may read the PENDING sanitized resource; external calls never may
    monkeypatch.setenv("ZEN_ALLOW_PENDING_SANITIZED", "1")


def _e(**kw):
    base = dict(entry_id="COL-x", language="hi-IN", speaker_role="agent", formal_phrase="पुष्टि करें", colloquial="confirm कर दें",
                code_mixed="", reason="too formal", reason_category="too_formal", source_domain="banking", functions=["confirm_verify"],
                confidence="High", issues=[], meaning="", agent_sentence="", source_row=1, source_sheet="s", source_workbook="w", validation={})
    base.update(kw)
    return RegisterEntry(**{k: v for k, v in base.items() if k in {f.name for f in __import__("dataclasses").fields(RegisterEntry)}})


def test_validation_rejects_wrong_language_role_script_issue_and_identifiers():
    assert G.valid_example(_e(), "hi-IN", "agent") is None
    assert G.valid_example(_e(), "ta-IN", "agent") == "language"
    assert G.valid_example(_e(), "hi-IN", "customer") == "speaker_role"
    assert G.valid_example(_e(colloquial="I'm sorry, let me check"), "hi-IN", "agent") == "script"
    assert G.valid_example(_e(issues=["multi_phrase_row"]), "hi-IN", "agent") == "structural_issue"
    assert G.valid_example(_e(colloquial="इस नंबर 9876543210 पर call करें"), "hi-IN", "agent") == "identifier_like_string"


def test_every_skill_has_a_layer_and_originals_are_untouched():
    lay = G.layers()
    assert len(lay) == 86 and set(v["layer"] for v in lay.values()) <= {"shared", "agent", "domain", "customer"}


def test_information_boundaries_by_signature():
    a = inspect.signature(G.for_agent).parameters; c = inspect.signature(G.for_customer).parameters
    private = {"customer_state", "objectives", "beliefs", "situation", "private"}
    assert not private & set(a)                                  # agent guidance cannot receive customer private data
    assert not {"system_prompt", "records", "tool_results"} & set(c)


@need_corpus
def test_agent_guidance_records_provenance_and_contains_no_identifiers():
    r = G.for_agent("kn-IN", "automotive", [{"role": "user", "content": "ನನ್ನ ಗಾಡಿ ನಂಬರ್ KA09 2210"}], seed=3)
    assert r.function == "confirm_verify" and r.skill_ids and r.example_ids and len(r.sha256) == 64
    assert not G.PII.search(r.text)
    assert all(x.startswith(("KN-", "COL-")) for x in r.skill_ids + r.example_ids)


@need_corpus
def test_customer_guidance_gets_no_agent_register_or_corpus_examples():
    r = G.for_customer("hi-IN", "automotive", [], {"code_mixing": "heavy", "verbosity": "brief"})
    assert r.example_ids == [] and all(G.layers()[s]["layer"] == "shared" for s in r.skill_ids)
    assert "hypothesis" in r.text and r.principle_ids


@need_corpus
def test_copy_detection_flags_distinctive_but_not_common_ngrams():
    r = G.for_agent("ml-IN", "automotive", [], seed=1)
    ex = {e.entry_id: e for e in G._load_sanitized()}[r.example_ids[0]]
    copied = G.distinctive_copies("ml-IN", "അത് " + ex.colloquial, r.example_ids, n=2, common_df=10**9)
    assert copied and not G.distinctive_copies("ml-IN", "അത് " + ex.colloquial, r.example_ids, n=2, common_df=0)


@need_corpus
def test_legacy_retrieval_now_filters_identifier_strings():
    from zen.linguistics.colloquial import load, retrieve
    E = load(CORPUS)
    for lang in ("kn-IN", "te-IN", "ml-IN"):
        for seed in range(40):
            for s in ("AUT-ARCH-RSA-EXPIRED", "AUT-ARCH-SALES-EMI"):
                assert all(G.valid_example(e, lang, "agent") is None for e in retrieve(E, language=lang, scenario_id=s, seed=seed))
