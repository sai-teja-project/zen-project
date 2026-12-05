"""Incident 4 (owner 2026-12-05): the privacy guard sits on EVERY outbound route and is blocking; no code path re-routes a refused payload."""
import json
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
NETWORK = re.compile(r"urlopen\(|requests\.(post|get)\(|httpx\.(post|AsyncClient|Client)\(|httpx\.get\(")
# files that make network calls WITHOUT sending prompt text, or that sit behind Client.complete (which guards); reviewed 2026-12-05
ALLOW = {"src/zen/providers/adapters.py": "behind Client.complete (privacy-guard/2 + full scope for judge stages)",
         "src/zen/live/selfcheck.py": "local healthz probe, no model", "scripts/turnshape_replay.py": "local proxy replay of synthetic text (reviewed)",
         "scripts/source_facts.py": "public web fetch, URL only; no prompt text"}


def test_every_raw_route_enforces_guard():
    bad = []
    for base in ("src", "scripts"):
        for f in (REPO / base).rglob("*.py"):
            rel = f.relative_to(REPO).as_posix(); src = f.read_text(encoding="utf-8")
            if NETWORK.search(src) and "enforce_route" not in src and rel not in ALLOW: bad.append(rel)
    assert not bad, f"outbound network code without enforce_route: {bad}"


def test_enforce_route_blocks_and_is_counts_only(monkeypatch, tmp_path):
    from zen.privacy import prod_index as P
    secret = "alpha bravo charlie delta echo foxtrot golf hotel"
    ix = P.ProdIndex.__new__(P.ProdIndex); ix.counts = {secret: 1}; ix.by_prefix = {secret[:P.MIN_CHARS]: [secret]}; ix.files = 1; ix.dropped_tracked = 0
    monkeypatch.setattr(P, "_IDX", ix)
    monkeypatch.setenv("ZEN_PRIVACY_GUARD", "0")                              # the env switch must NOT disable the route guard
    log = tmp_path / "g.jsonl"
    with pytest.raises(P.PrivacyGuardRefusal) as e: P.enforce_route("glm", "rubric", "call: " + secret, log=log)
    assert secret not in str(e.value) and secret not in log.read_text()      # counts only, never the text
    assert json.loads(log.read_text())["hits"][0]["words"] == 8
    P.enforce_route("glm", "rubric", "an unrelated clean payload with nothing flagged")


def test_judge_stages_use_full_scope(monkeypatch):
    from zen.privacy import prod_index as P
    from zen.providers.base import LLMRequest, Message
    secret = "alpha bravo charlie delta echo foxtrot golf hotel"
    ix = P.ProdIndex.__new__(P.ProdIndex); ix.counts = {secret: 1}; ix.by_prefix = {secret[:P.MIN_CHARS]: [secret]}; ix.files = 1; ix.dropped_tracked = 0
    monkeypatch.setattr(P, "_IDX", ix)
    judge = LLMRequest(system="rubric", messages=[Message(role="user", content=secret)], tools=[], stage="screen_escape_factcheck", max_tokens=5, metadata={})
    gen = LLMRequest(system="rubric", messages=[Message(role="user", content=secret)], tools=[], stage="v3_caller", max_tokens=5, metadata={})
    assert P.check_request(judge) and not P.check_request(gen)               # generation scope (amendment 7) unchanged; judge stages blocked


def test_no_user_message_fallback_in_escape_check():
    s = (REPO / "scripts/screen_escape_check.py").read_text()
    assert "transcript_in_user_message" not in s and "user + \"\\n\\n\" + ask" not in s


def test_allowlist_honours_only_approved_entries(tmp_path):
    """owner 2026-12-05: the reviewed allowlist is the only exception path; proposed or unlisted entries never skip the guard."""
    import hashlib, json
    from zen.privacy import prod_index as P
    s = "yeh ek khaas wakya hai jo sirf test mein aata hai ji"
    h = hashlib.sha1(" ".join(P._WORD.findall(s)).encode()).hexdigest()[:12]
    root = tmp_path / "prod"; (root / "privacy_review").mkdir(parents=True)
    ix = P.ProdIndex.__new__(P.ProdIndex); ix.root = root; ix.counts = {s: 1}; ix.by_prefix = {s[:P.MIN_CHARS]: [s]}
    for status, skipped in (("proposed", False), ("rejected", False), ("approved", True)):
        (root / "privacy_review" / "ALLOWLIST.json").write_text(json.dumps({"entries": [{"id": h, "status": status}]}))
        ix.__dict__.pop("_allow", None)
        assert (ix.guard_hits("kuch " + s + " aur") == []) is skipped, status
