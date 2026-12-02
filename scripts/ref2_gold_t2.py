"""GOLD-T2 realism against the REF-2 reference (no model calls). Same measurement as production (ref2-metrics/1): agent text as
generated, caller text = the STT output (stt_final), as in production transcripts. Per language (hi-IN -> hi, ta-IN -> ta) and per
statistic: GOLD-T2 value, production value, CI, source slice, n, label, and a verdict:
  inside      the GOLD-T2 value is inside the production 95% CI (or inside the stated tolerance for a non-pass/fail statistic)
  above/below outside it
  report-only the statistic is not used for pass/fail (low n, domain-sensitive, or not comparable)
Barge-ins are reported from GOLD-T2 events (tts_interrupted per agent turn) next to the production transcript proxy: not comparable.
Usage: ref2_gold_t2.py <gold_t2_run_dir> <out.json>"""
import json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
NOT_COMPARABLE = {"barge_in_proxy_rate_per_agent_turn"}


def turns_of(trace: dict) -> list[tuple[str, str]]:
    out = []
    for e in trace.get("events") or []:
        if e.get("type") == "agent_generated": out.append(("agent", e.get("raw_text") or ""))
        elif e.get("type") == "stt_final": out.append(("caller", e.get("text") or ""))
    return out


def main(run: Path, dst: Path):
    from zen.evaluation import ref2_metrics as M
    ref = json.loads((REPO / "registries/linguistic/production_aggregates/ref2_reference_v2.json").read_text())["reference"]
    by = {"hi": [], "ta": []}; barge = {"hi": [0, 0], "ta": [0, 0]}
    for f in sorted((run / "calls").glob("*.json")):
        d = json.loads(f.read_text()); lang = d["plan"]["language"][:2]; ev = d["trace"].get("events") or []
        by[lang].append(M.features(turns_of(d["trace"])))
        barge[lang][0] += sum(1 for e in ev if e.get("type") == "tts_interrupted"); barge[lang][1] += sum(1 for e in ev if e.get("type") == "agent_generated")
    out = {}
    for lang, fs in by.items():
        g = M.aggregate(fs, 1000); r = ref[lang]; rows = {}
        for k, pv in r["stats"].items():
            gv = (g["stats"].get(k) or {}).get("value")
            if gv is None or pv.get("value") is None: continue
            band = pv.get("tolerance_ci95_x2") if not pv.get("use_in_pass_fail") and pv.get("tolerance_ci95_x2") else (pv.get("ci95_conservative") or pv.get("ci95"))
            if band is None: verdict = "no CI"
            else: verdict = "inside" if band[0] <= gv <= band[1] else ("above" if gv > band[1] else "below")
            use = bool(pv.get("use_in_pass_fail")) and k not in NOT_COMPARABLE
            rows[k] = {"gold_t2": gv, "gold_t2_ci95": (g["stats"].get(k) or {}).get("ci95"), "production": pv["value"], "band": band,
                       "source_slice": pv.get("source_slice"), "n_calls": pv.get("n_calls"), "label": pv.get("label"),
                       "use_in_pass_fail": use, "verdict": verdict if use else f"report-only ({verdict})"}
        out[lang] = {"gold_t2_calls": len(fs), "gold_t2_agent_turns": g.get("n_agent_turns"), "reference_basis": r["basis"],
                     "fallback": r["fallback"], "barge_in_events_per_agent_turn": round(barge[lang][0] / max(1, barge[lang][1]), 3),
                     "rows": rows}
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return out


if __name__ == "__main__":
    r = main(Path(sys.argv[1]).expanduser(), Path(sys.argv[2]))
    for lang, v in r.items():
        print(f"== {lang} (GOLD-T2 {v['gold_t2_calls']} calls; reference {v['reference_basis']}; barge-in events/agent turn {v['barge_in_events_per_agent_turn']})")
        for k, x in sorted(v["rows"].items()):
            print(f"  {k:48s} T2 {x['gold_t2']!s:>6} prod {x['production']!s:>6} {x['band']} n={x['n_calls']} {x['label'][:28]:28s} {x['verdict']}")
