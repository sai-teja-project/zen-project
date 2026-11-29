from zen.simulation.engine import conversational_request


def test_conversational_framing_roles_and_rules():
    sys0 = "PRIVATE\nOn each turn you receive what you heard and your own running notes. RULES"
    heard = ["agent: namaste", "you: haan", "agent: kab aaoge?"]
    s, msgs = conversational_request(sys0, heard, "notes {}", "EX")
    assert [m.role for m in msgs] == ["user", "assistant", "user"]
    assert "EX" in s and "notes {}" in s and "On each turn you receive what you heard" not in s
    s2, m2 = conversational_request(sys0, ["agent: a", "you: b"], "n", "")
    assert m2[-1].role == "user" and m2[-1].content == "(the agent has stopped talking)"
    _, m3 = conversational_request(sys0, [], "n", "")
    assert m3[0].content == "(call connected)"


def test_prod_exemplar_selection_is_purpose_stratified_and_excludes_own_family(tmp_path, monkeypatch):
    monkeypatch.setenv("ZEN_EXEMPLARS_AUTHORISED", "1")         # synthetic windows; the privacy gate is off by default
    import json
    from zen.simulation.engine import exemplar_block
    w = [{"family": f"F{i % 3}", "source": f"s{i}", "purpose": p, "lines": [["agent", "q"], ["caller", p]]}
         for i, p in enumerate(["answer", "acknowledgement", "refusal_or_negative", "disclosure", "repair_request", "answer"] * 4)]
    f = tmp_path / "r.json"; f.write_text(json.dumps({"provenance_label": "x", "windows": w}))
    blk, src = exemplar_block("F0", k=5, path=str(f))
    purposes = {x["purpose"] for x in w if x["source"] in src}
    assert len(src) == 5 and len(purposes) >= 4
    assert not any(x["family"] == "F0" for x in w if x["source"] in src)


def test_agent_exemplars_never_enter_the_deployer_prompt():
    import inspect
    from zen.simulation import engine
    src = inspect.getsource(engine.Agent.__init__)
    assert "world.agent_system_prompt = self.system" not in src and "AGENT_EXEMPLARS" in src
