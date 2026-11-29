from zen.sampling.sampler import Sampler, fault_plan, load_sampling_config, violations


def test_reproducible():
    a = [c.model_dump() for c in Sampler(42).sample(20)]
    b = [c.model_dump() for c in Sampler(42).sample(20)]
    assert a == b
    assert a != [c.model_dump() for c in Sampler(43).sample(20)]


def test_constraints_hold():
    rules = load_sampling_config()["constraints"]
    for c in Sampler(7).sample(200):
        assert violations(c, rules) == []
        if c.scenario_id == "AUT-ARCH-RSA-EXPIRED":
            assert c.environment["setting"] not in ("quiet_home", "office")


def test_no_duplicates_and_all_languages():
    cs = Sampler(1).sample(120)
    assert len({c.config_id for c in cs}) == 120
    assert {c.language for c in cs} == {"hi-IN", "ta-IN", "te-IN", "kn-IN", "ml-IN", "mr-IN"}


def test_simple_calls_have_no_faults():
    for c in Sampler(3).sample(150):
        if c.complexity == "simple":
            assert fault_plan(c.business_system) == []


def test_matched_multilingual_family():
    base = Sampler(5).sample_one(scenario_id="AUT-ARCH-ESTIMATE")
    fam = Sampler.matched_multilingual(base, ["hi-IN", "ta-IN", "ml-IN"], 9)
    assert len({c.family_id for c in fam}) == 1
    assert {c.language for c in fam} == {"hi-IN", "ta-IN", "ml-IN"}
    assert len({c.config_id for c in fam}) == 3
    strip = lambda c: {**c.semantic_key(), "customer": {k: v for k, v in c.customer.items() if k != "name"}}
    assert strip(fam[0]) == strip(fam[1])


def test_counterfactual_family():
    base = Sampler(5).sample_one(scenario_id="AUT-ARCH-RESCHEDULE")
    fam = Sampler.counterfactual(base, {"clean": {"business_system.reschedule_appointment": "normal"},
                                        "timeout_after": {"business_system.reschedule_appointment": "timeout_after_commit"}})
    assert fam[0].family_id == fam[1].family_id and fam[0].mode == "diagnostic"
    assert fault_plan(fam[1].business_system)[0]["type"] == "timeout_after_commit"
