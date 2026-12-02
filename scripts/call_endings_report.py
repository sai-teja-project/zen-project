"""amendment 14 report (owner 2026-11-30; no model calls): per call in GOLD-T2..T4, caller and agent turn counts, whether the turn cap
was hit, how the call ended (agent closing / caller line / cap / per-turn stop) and whether the scenario's goal action happened.
Usage: call_endings_report.py <out.json> <run>..."""
import glob, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from zen.engine import call_ending as CE  # noqa: E402


def rows(run: Path) -> list[dict]:
    out = []
    for f in sorted(glob.glob(str(run / "calls/*.json"))):
        d = json.loads(Path(f).read_text()); t = d["trace"]; s = d.get("side") or {}; arch = d["plan"]["archetype"]
        en = CE.ending(t, s); g = CE.goal_status(arch, t.get("events") or [])
        out.append({"run": run.name, "call": d["plan"]["plan_id"], "lang": d["plan"]["language"][:2], "archetype": arch,
                    "outcome_planned": d["plan"].get("outcome_planned"), **en, "goal": g["label"],
                    "goal_expected": " | ".join("+".join(c) for c in g["goal_sets"]), "status_only_allowed": g["status_only_allowed"],
                    "ending_issues": CE.ending_issues(t, s, arch), "gates_as_generated": sorted(d.get("gates") or {})})
    return out


if __name__ == "__main__":
    allr = [r for x in sys.argv[2:] for r in rows(Path(x).expanduser())]
    Path(sys.argv[1]).write_text(json.dumps({"version": CE.VERSION, "rows": allr}, ensure_ascii=False, indent=1))
    for r in allr:
        print(f"{r['run']:8} {r['call'][-3:]} {r['lang']} {r['archetype'][9:]:17} A{r['agent_turns']:>2} C{r['caller_turns']:>2} cap={'Y' if r['cap_hit'] else '-'} "
              f"{r['how']:34} goal={r['goal']:32} {'INCOMPLETE' if r['ending_issues'] else ''}")
