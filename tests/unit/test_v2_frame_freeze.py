"""FINAL PLAN A4 addition: sampling-frame/1 and v2-freeze/1."""
from zen.engine import frame as F
from zen.engine import v2_freeze as Z
from zen.registries.domain import load_scenarios


def test_frame_catalog_only_and_direction_kept():
    f = F.frame(); A = load_scenarios("automotive")
    cat = F.catalog(); ids = {c["id"] for c in cat["composites"]} | {s["id"] for u in cat["use_cases"] for s in u["scenarios"]}
    assert all(u["unit"] in ids for u in f["units"]) and all(b["unit"] in ids for b in f["blocked"])
    assert all(u["direction"] == A[u["archetype"]].direction for u in f["units"])
    assert len(f["units"]) + len(f["blocked"]) == f["counts"]["composites_total"] + f["counts"]["scenarios_total"]
    assert all(b["reason"] for b in f["blocked"])


def test_floor_then_weighted():
    fl = F.floor_units(); f = F.frame()
    assert len(fl) == sum(u["floor"] for u in f["units"])
    done = {}
    for k in range(len(fl)):
        u = F.pick_unit(k, 1, done); assert u["why"] == "floor"; done[u["unit"]] = done.get(u["unit"], 0) + 1
    assert F.pick_unit(len(fl), 1, done)["why"].startswith("weighted")
    w = F.cell_weights(); assert abs(sum(w["weights"].values()) - 1) < 1e-9 and w["provenance"]["direction"].startswith("production")


def test_caller_respects_constraints_and_is_seeded():
    a = F.caller(1, "P1", "AUT-ARCH-ESTIMATE"); assert a == F.caller(1, "P1", "AUT-ARCH-ESTIMATE")
    for k in range(40):
        c = F.caller(k, f"P{k}", "x")
        assert not (c["initial_emotion"] == "calm" and c["traits"]["interruption_tendency"] == "high")
        assert set(c["calibration"].values()) == {"assumed"}


def test_weights_and_freeze_checks():
    u = F.frame()["units"][0]
    call = {"trace_id": "T", "language": "hi-IN", "direction": u["direction"], "frame_unit": {"unit": u["unit"], "kind": u["kind"], "use_case": u["use_case"]},
            "conditions": [{"sub_axis": "A06.S01", "condition": "call_event:no_input"}], "assigned_boundaries": {"A06.S01": "E5"},
            "items": [{"sub_axis": "A06.S01", "boundary": "E5"}, {"sub_axis": "A05.S05", "boundary": "E9"}, {"sub_axis": "A07.S03", "boundary": "E11"}]}
    assert Z.condition_of(call, call["items"][0]) == "call_event:no_input" and Z.condition_of(call, call["items"][1]) == "clean"
    assert Z.item_weight(call, call["items"][0]) < Z.item_weight(call, call["items"][1])
    pw = Z.production_weighted([{"call": call, "item": i, "pass": k != 0} for k, i in enumerate(call["items"])])
    assert pw["items"] == 3 and 0 < pw["score"] < 1                                     # A06.S01, A05.S05, A07.S03 are all validated
    ds = Z.datasheet({"calls": [call]})
    assert abs(ds["clean_vs_faulted"]["clean_share"] - 2 / 3) < 1e-9 and ds["cells_below_floor"]
    probs = Z.freeze_checks({"calls": [call]})
    assert any("clean share" in p for p in probs)
    assert any("not an executable catalog unit" in p for p in Z.freeze_checks({"calls": [{**call, "frame_unit": {"unit": "AUT-X99"}}]}))


def test_select_items_meets_clean_share_deterministically():
    calls = [{"trace_id": f"T{k}", "assigned_boundaries": {"A06.S01": "E1"}, "conditions": [{"sub_axis": "A06.S01", "condition": "call_event:no_input"}],
              "items": [{"sub_axis": "A06.S01", "boundary": "E1"}] + [{"sub_axis": "A02.S03", "boundary": f"E{j}"} for j in range(2, 9)]} for k in range(10)]
    a, b = Z.select_items({"calls": calls}, 3), Z.select_items({"calls": calls}, 3)
    assert a == b and abs(a["clean_share"] - 0.30) <= 0.05 and a["faulted"] == 10 and len(a["dropped_clean"]) == 70 - a["clean_kept"]
