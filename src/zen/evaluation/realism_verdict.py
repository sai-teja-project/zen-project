"""realism-verdict/1 (owner 2026-12-01): a per-call REALISM VERDICT against the production (ref2) bands, so a call that passes every gate but breaches
production rhythm (consent questions 0.31-0.39 vs production 0.02-0.04) no longer reads as a good call.

PRE-REGISTERED tolerances (fixed 2026-12-02, before any re-run data; disclosed: the stat list and thresholds were chosen after the owner's reading of
the phase-1 calls, which is why phase-1 results stay PROVISIONAL):
- a statistic BREACHES when the call's value is outside its production band widened by one band half-width on each side (a single call varies far more
  than the corpus, so the corpus 95% interval itself is not used as a pass line); ref2's own tolerance band is used where it has one;
- statistics: question_ending_rate, consent_back_to_back_rate, unprompted_offer_rate, q_kind_rate.consent (policy-governed: counted, flagged),
  agent_words.all.p90, caller_words.statement.p90, caller_words.all.p90; report only: silence (it is a designed plant, so a short call always breaches), self_correction, partial_id;
- script failures count: one breach for any agent native/English rule failure, one for any caller STT-profile violation;
- verdict: REALISTIC = 0 breaches; BORDERLINE = 1-2; UNREALISTIC = 3 or more, or 2 or more of the CORE statistics (question_ending_rate,
  consent_back_to_back_rate, agent_words.all.p90, caller_words.statement.p90);
- n caveat: a call with fewer than 8 agent turns, or a statistic with fewer than 5 units, is marked low-n (its breach still counts, flagged).
A GOLD gate on this verdict is PROPOSED, not applied."""
from __future__ import annotations

VERSION = "realism-verdict/1"
COUNTED = ("question_ending_rate", "consent_back_to_back_rate", "unprompted_offer_rate", "q_kind_rate.consent", "agent_words.all.p90",
           "caller_words.statement.p90", "caller_words.all.p90")
CORE = ("question_ending_rate", "consent_back_to_back_rate", "agent_words.all.p90", "caller_words.statement.p90")
REPORT_ONLY = ("silence_rate_per_caller_turn", "self_correction_rate_per_caller_turn", "partial_id_rate_per_caller_turn", "q_kind_rate.check_in", "q_kind_rate.choice", "q_kind_rate.missing_value")


def band(pv: dict) -> list | None:
    b = pv.get("tolerance_ci95_x2")
    if b: return list(b)
    ci = pv.get("ci95_conservative") or pv.get("ci95")
    if not ci: return None
    h = (ci[1] - ci[0]) / 2
    return [ci[0] - h, ci[1] + h]


def verdict(ref_stats: dict, agg_stats: dict, agent_turns: int, script_agent_fail: int, script_caller_violations: int) -> dict:
    rows, breaches, core = {}, [], 0
    for k in COUNTED + REPORT_ONLY:
        pv, a = ref_stats.get(k) or {}, agg_stats.get(k) or {}
        v, b = a.get("value"), band(pv)
        if v is None or b is None: rows[k] = {"value": v, "position": "n/a"}; continue
        pos = "below" if v < b[0] else "above" if v > b[1] else "inside"
        rows[k] = {"value": v, "production": pv.get("value"), "tolerance_band": [round(b[0], 3), round(b[1], 3)], "position": pos, "counted": k in COUNTED,
                   "policy_governed": bool(pv.get("policy_governed")), "low_n": (a.get("n_units") or 0) < 5, "slice": pv.get("source_slice")}
        if pos != "inside" and k in COUNTED:
            breaches.append(k); core += k in CORE
    if script_agent_fail: breaches.append("agent_script_rule"); rows["agent_script_rule"] = {"value": script_agent_fail, "position": "fail", "counted": True}
    if script_caller_violations: breaches.append("caller_stt_profile"); rows["caller_stt_profile"] = {"value": script_caller_violations, "position": "fail", "counted": True}
    n = len(breaches)
    v_ = "UNREALISTIC" if n >= 3 or core >= 2 else "BORDERLINE" if n else "REALISTIC"
    return {"version": VERSION, "verdict": v_, "breaches": breaches, "core_breaches": core, "low_n_call": agent_turns < 8, "stats": rows}


def rank_key(spotless: int, completed: int, realistic: int) -> tuple:
    """settings rank on spotless rate first, then on the share of calls that are also REALISTIC."""
    return (-(spotless / completed if completed else 0.0), -(realistic / completed if completed else 0.0))
