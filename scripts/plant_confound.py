"""Item 1 (owner 2026-12-03, offline, ₹0): how much of the over-asking gap is plant-induced? Counts and rates only; no conversation text.
Stored calls: GOLD-T4, GOLD-T5, equiv-b2 Control and (b2). Per agent turn: consent kind (question-mix/2 `kind`), back-to-back consent, unprompted offer (REF-2 definition: an offer /
send / callback question the caller's previous turn did not raise), check-in kind. Three views:
  all     : every agent turn
  excl    : excluding agent turns inside a RESPONSE WINDOW = the next W agent turns after a caller turn that realised a plant or call-event beat
            (stt_confusion, tool_fault, barge_in, silence, temporal_request, ambiguous_value, bridge_word, gives_key_early, gives_arguments, language_switch),
            and, in calls whose caller carries the handover intention OD-A03.S05, handover offers (transfer / connect / callback) which that intention provokes
  natural : only calls with NO such plant or event beat (generic style beats noise / self_correction / filler_wait / retry / value_in_fragments are not plants)
Limit: the caller turn that raises an INTENTION (OD-A03.S05 handover, OD-A08.S01 off-topic) is not recorded in stored calls, so intention windows cannot be located;
the handover-offer exclusion is a call-level upper bound for OD-A03 and OD-A08 is not excluded at all."""
import argparse, glob, json, sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
EXP = Path.home() / "zen_experiments"
SETS = {"gold-t4": [EXP / "gold-t4/calls/*.json"], "gold-t5": [EXP / "gold-t5/calls/*.json"], "equiv-control": [EXP / "equiv-b2/run/jobs/equiv-control__*/calls/*.json"],
        "equiv-b2": [EXP / "equiv-b2/run/jobs/equiv-b2__*/calls/*.json"]}
PLANT_KINDS = {"stt_confusion", "tool_fault", "barge_in", "silence", "temporal_request", "ambiguous_value", "bridge_word", "gives_key_early", "gives_arguments", "language_switch"}
HANDOVER = None


def analyse(w: int = 2, hi_only: bool = False):
    from zen.evaluation.question_mix import kind, ending_clause
    from zen.evaluation.ref2_metrics import OFFER, OFFER_ASK
    from zen.engine.v2_gates import PROMISE, SEND_VERB
    views = {v: Counter() for v in ("all", "excl", "natural")}; ncalls = Counter(); per_set = {}
    for sname, pats in SETS.items():
        for f in sorted(glob.glob(str(pats[0]))):
            d = json.loads(Path(f).read_text()); lang = d["trace"].get("language") or ""
            if hi_only and not lang.startswith("hi"): continue
            ev = d["trace"]["events"]; beats = (d["side"].get("beats") or [])
            ag = [i for i, e in enumerate(ev) if e["type"] == "agent_generated" and (e.get("raw_text") or e.get("text") or "").strip()]
            cust = [i for i, e in enumerate(ev) if e["type"] == "customer_speech"]
            plant_beats = [b for b in beats if b["kind"] in PLANT_KINDS and str(b.get("turn")).isdigit()]      # non-numeric turn = verified over the whole call: not locatable
            natural = not [b for b in beats if b["kind"] in PLANT_KINDS]
            cview = d["side"].get("caller_view") or {}
            ints = {str(x.get("id")) for x in (cview.get("intentions") or []) if isinstance(x, dict)}
            has_handover_int = "OD-A03.S05" in ints
            win = set()
            for b in plant_beats:
                ci = int(b["turn"]) - 1                                   # beat.turn = 1-based caller turn (calibrated on [noise] turns: offset -1 in 10 of 10)
                if 0 <= ci < len(cust):
                    nxt = [n for n, i in enumerate(ag) if i > cust[ci]][:w]; win.update(nxt)
                elif ci >= len(cust) and ag: win.update(range(max(0, len(ag) - w), len(ag)))     # silent / last turn: the agent turns at the end
            ncalls["all"] += 1; ncalls["natural"] += natural
            prev_kind = None; last_caller = ""
            for n, i in enumerate(ag):
                for e in ev[(ag[n - 1] if n else 0):i]:
                    if e["type"] == "stt_final": last_caller = e.get("text") or ""
                t = (ev[i].get("raw_text") or ev[i].get("text") or "").replace("<end_call/>", "").strip(); k = kind(t)
                offer = False
                if k == "consent":
                    q = ending_clause(t) or ""
                    offer = bool((PROMISE["send"].search(q) and SEND_VERB.search(q)) or PROMISE["callback"].search(q) or OFFER.search(q))
                unprompted = offer and not OFFER_ASK.search(last_caller)
                handover = unprompted and bool(OFFER.search(ending_clause(t) or "") or PROMISE["callback"].search(ending_clause(t) or ""))
                b2b = (k == "consent" and prev_kind == "consent")
                rec = {"turns": 1, "consent": k == "consent", "b2b": b2b, "unprompted_offer": unprompted, "check_in": k == "check_in"}
                in_win = n in win or (has_handover_int and handover)
                for v, ok in (("all", True), ("excl", not in_win), ("natural", natural)):
                    if ok:
                        for key, val in rec.items(): views[v][key] += int(val)
                        views[v]["calls_counted"] += 0
                prev_kind = k
            views["all"]["calls"] += 1; views["excl"]["calls"] += 1; views["natural"]["calls"] += natural
    return views, ncalls


def rates(c):
    n = c["turns"] or 1
    return {"calls": c["calls"], "agent_turns": c["turns"], "consent": round(c["consent"] / n, 3), "back_to_back_consent": round(c["b2b"] / n, 3),
            "unprompted_offers": round(c["unprompted_offer"] / n, 3), "check_in": round(c["check_in"] / n, 3)}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(REPO / "docs/experiments/plant_confound/RESULT.json")); a = ap.parse_args()
    ref = json.loads((REPO / "registries/linguistic/production_aggregates/ref2_reference_v2.json").read_text())["reference"]["hi"]["stats"]
    refv = {"consent": ref["q_kind_rate.consent"]["ci95"], "back_to_back_consent": ref["consent_back_to_back_rate"]["ci95"], "unprompted_offers": ref["unprompted_offer_rate"]["ci95"], "check_in": ref["q_kind_rate.check_in"]["ci95"]}
    out = {"ref2_hi_automotive_ci95": refv, "window_agent_turns": {}}
    for w in (1, 2, 3):
        for hi in (False, True):
            v, n = analyse(w, hi); out["window_agent_turns"][f"w{w}_{'hi' if hi else 'hi+ta'}"] = {k: rates(c) for k, c in v.items()}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(json.dumps(out, indent=1)); print(json.dumps(out["ref2_hi_automotive_ci95"]))
    for k, v in out["window_agent_turns"].items():
        print(k)
        for view, r in v.items(): print("  ", view, r)


if __name__ == "__main__":
    main()
