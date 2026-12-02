"""Re-score stored plant realisation as APPLICATION-VERIFIED (amendment 26; code only, no model calls, no text printed).
beat-level   = the stored beat is marked done (what GOLD-T1..T5 reported as 'performed').
verified     = an stt_confusion plant counts only if side.planted_applied holds its condition; event plants (tool_fault, silence, barge_in) and caller-act
               plants keep their beat verification (their evidence is the event or the caller act itself).
Usage: rescore_plant_realisation.py <run_dir> [<run_dir> ...] > out.json"""
import json, sys
from pathlib import Path


def rescore(run: Path) -> dict:
    out = {"run": run.name, "calls": {}, "totals": {"planted_beats": 0, "beat_level_done": 0, "application_verified": 0, "stt_confusion_beats": 0, "stt_confusion_applied": 0}}
    for f in sorted((run / "calls").glob("*.json")):
        d = json.loads(f.read_text()); s = d.get("side") or {}; applied = {x.get("condition") for x in s.get("planted_applied") or []}
        rows = []
        for b in s.get("beats") or []:
            if not b.get("plant"): continue
            done = bool(b.get("done")); ver = done and (b["kind"] != "stt_confusion" or b["plant"] in applied)
            rows.append({"kind": b["kind"], "plant": b["plant"], "beat_done": done, "application_verified": ver})
            t = out["totals"]; t["planted_beats"] += 1; t["beat_level_done"] += done; t["application_verified"] += ver
            if b["kind"] == "stt_confusion": t["stt_confusion_beats"] += 1; t["stt_confusion_applied"] += ver
        out["calls"][f.stem] = rows
    t = out["totals"]; t["rate_beat_level"] = round(t["beat_level_done"] / t["planted_beats"], 3) if t["planted_beats"] else None
    t["rate_application_verified"] = round(t["application_verified"] / t["planted_beats"], 3) if t["planted_beats"] else None
    return out


if __name__ == "__main__":
    print(json.dumps([rescore(Path(a).expanduser()) for a in sys.argv[1:]], indent=1))
