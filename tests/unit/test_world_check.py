"""world-consistency/1 and record-values/1 model swaps."""
import glob

from zen.simulation.world_check import issues


def test_flags_scooter_wrong_type_bad_variant_and_price():
    assert issues({"vehicles": {"UP1": {"model": "Activa", "type": "scooter"}}})                       # two-wheeler in a car archetype
    assert issues({"vehicles": {"UP1": {"model": "Creta", "type": "scooter"}}})                        # wrong type
    assert issues({"bookings": {"BK-1": {"model": "Creta", "variant": "ZX9"}}})                        # unknown variant
    assert issues({"quotes": [{"model": "Creta", "variant": "SX", "ex_showroom": 400000}]})            # price outside the model range
    assert not issues({"quotes": [{"model": "Creta", "variant": "SX(O)", "ex_showroom": 1632000}], "vehicles": {"UP1": {"model": "Venue", "type": "car"}}})


def test_every_stored_situation_is_consistent_after_variation():
    from zen.simulation.author_mode import remap_ids, vary_records
    from zen.simulation.situation import build, load, situations_dir
    for f in sorted(glob.glob(str(situations_dir() / "*.yaml"))):
        s = load(f); s = s.model_copy(update={"id": s.id + "-T"}); w = build(s); remap_ids(w, s)
        for lang in ("hi-IN", "ta-IN"):
            vary_records(w, s, lang)
        assert not issues(w.initial_state), (f, issues(w.initial_state)[:2])


def test_models_with_variant_or_price_keep_their_model():
    from types import SimpleNamespace
    from zen.simulation.author_mode import vary_records
    w = SimpleNamespace(initial_state={"context": {"city": "Lucknow", "dealer": "Awadh Motors"},
                                       "bookings": {"BK-1": {"model": "Creta", "variant": "SX(O)", "amount_paid": 50000}}}, agent_system_prompt="Creta SX(O)")
    vary_records(w, SimpleNamespace(id="X1"), "ta-IN")
    assert w.initial_state["bookings"]["BK-1"]["model"] == "Creta" and w.initial_state["context"]["city"] in ("Chennai", "Coimbatore", "Madurai", "Tiruchirappalli", "Salem")
