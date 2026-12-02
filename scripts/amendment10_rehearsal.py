"""Amendment 10 dress rehearsal (free; mock models only; no API call). Runs the 12 GOLD-T2 plans through the real v3 engine with the mock
agent/caller twice, ZEN_CALLER_REALISM off and on, and measures (ref2-metrics/1, caller text = STT output) the caller turn length and
the STT script shares per language against the REF-2 ranges.

The mock caller FOLLOWS the length note exactly, so the rehearsal measures the plan (the band distribution) and the STT channel, not
whether the real caller model (Opus) follows the note. That needs a paid run.
Usage: amendment10_rehearsal.py <plans.json> <out_dir>"""
import json, os, statistics as st, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
BK = {"1-2": (1, 2), "3-5": (3, 5), "6-10": (6, 10), "11-20": (11, 20), "21-40": (21, 40), "41+": (41, 10**6)}


def run(plans: Path, out: Path, flag: str) -> None:
    env = {**os.environ, "ZEN_V3_GOLD": "1", "ZEN_CALLER_REALISM": flag, "ZEN_DIAG_FP": "0", "ZEN_PRIVACY_GUARD": "0"}
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(REPO / ".venv/bin/python"), str(REPO / "scripts/v2_run.py"), str(out), "--calls", "12", "--seed", "2001",
                    "--resume-plans", str(plans), "--start", "0", "--profile", "zen-v3", "--mock"], env=env, cwd=REPO,
                   stdout=open(out / "run.log", "w"), stderr=subprocess.STDOUT, check=False)


def measure(out: Path) -> dict:
    from zen.evaluation import ref2_metrics as M
    from zen.simulation.stt_channel import script_of
    res = {}
    for f in sorted((out / "calls").glob("*.json")):
        d = json.loads(f.read_text()); lang = d["plan"]["language"][:2]
        ev = d["trace"].get("events") or []
        cw = [len((e.get("text") or "").split()) for e in ev if e.get("type") == "stt_final" and (e.get("text") or "").strip()]
        sc = [script_of(e.get("text") or "") for e in ev if e.get("type") == "stt_final" and (e.get("text") or "").strip()]
        plan_b = [x["band"] for x in (d.get("side") or {}).get("caller_length_plan") or []]
        r = res.setdefault(lang, {"calls": 0, "words": [], "scripts": [], "per_call_latin": [], "planned": []})
        r["calls"] += 1; r["words"] += cw; r["scripts"] += sc; r["planned"] += plan_b
        s = [x for x in sc if x != "empty"]
        if s: r["per_call_latin"].append(round(sum(x == "latin" for x in s) / len(s), 2))
    out_ = {}
    for lang, r in res.items():
        w = r["words"]; s = [x for x in r["scripts"] if x != "empty"]
        out_[lang] = {"calls": r["calls"], "caller_turns": len(w), "caller_median": st.median(w) if w else None,
                      "caller_p90": sorted(w)[int(0.9 * (len(w) - 1))] if w else None,
                      "buckets": {b: round(sum(1 for x in w if lo <= x <= hi) / len(w), 3) for b, (lo, hi) in BK.items()} if w else {},
                      "planned_bands": {b: round(r["planned"].count(b) / len(r["planned"]), 3) for b in BK} if r["planned"] else None,
                      "script_share": {k: round(sum(x == k for x in s) / len(s), 3) for k in ("latin", "native", "mixed")} if s else {},
                      "per_call_latin_share": r["per_call_latin"]}
    return out_


def main(plans: Path, base: Path):
    agg = json.loads((REPO / "registries/linguistic/production_aggregates/caller_realism_v2.json").read_text())
    ref = json.loads((REPO / "registries/linguistic/production_aggregates/ref2_reference_v2.json").read_text())["reference"]
    rep = {"production": {l: {"caller_median": ref[l]["stats"]["caller_words.all.median"], "buckets": agg[l]["caller_words"]["buckets"],
                              "stt_script": {k: ref[l]["stats"][f"stt_script_share.{k}"] for k in ("latin", "native", "mixed")},
                              "label": ref[l]["stats"]["caller_words.all.median"].get("label"), "source_slice": agg[l]["source_slice"]}
                          for l in ("hi", "ta")}}
    for flag, name in (("0", "off"), ("1", "on")):
        run(plans, base / name, flag); rep[name] = measure(base / name)
    (base / "REHEARSAL.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str))
    return rep


if __name__ == "__main__":
    r = main(Path(sys.argv[1]).expanduser(), Path(sys.argv[2]).expanduser())
    for lang in ("hi", "ta"):
        p = r["production"][lang]
        print(f"== {lang}: production caller median {p['caller_median']['value']} {p['caller_median'].get('ci95')} ({p['label']}); "
              f"buckets {p['buckets']}; STT latin {p['stt_script']['latin']['value']} {p['stt_script']['latin'].get('ci95')}")
        for name in ("off", "on"):
            x = r[name].get(lang) or {}
            print(f"   {name:3s}: calls {x.get('calls')} turns {x.get('caller_turns')} median {x.get('caller_median')} p90 {x.get('caller_p90')} "
                  f"buckets {x.get('buckets')} script {x.get('script_share')}")
            if name == "on": print(f"        planned bands {x.get('planned_bands')}; per-call latin share {x.get('per_call_latin_share')}")
