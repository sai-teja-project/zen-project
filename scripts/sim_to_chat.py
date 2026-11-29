"""Convert simulated call records to the production chat_history representation (customer = STT text, agent = delivered
speech) so production analysis scripts (annotate_dialogue_acts, interaction_intel) measure both with the same instrument.
Usage: python scripts/sim_to_chat.py <out.jsonl> <label>=<glob> [...]"""
import glob, json, sys
from pathlib import Path
with open(sys.argv[1], "w", encoding="utf-8") as fh:
    for spec in sys.argv[2:]:
        label, pat = spec.split("=", 1)
        for f in sorted(glob.glob(pat)):
            r = json.loads(Path(f).read_text()); ch = []
            for e in (r.get("trace") or {}).get("events") or []:
                if e["type"] == "stt_final" and e.get("text"):
                    ch.append({"role": "user", "content": e["text"]})
                elif e["type"] == "agent_generated":
                    d = (e.get("delivered_text") if e.get("delivered_text") is not None else e.get("raw_text") or "").replace("<end_call/>", "").strip()
                    if d:
                        ch.append({"role": "assistant", "content": d})
            fh.write(json.dumps({"call_id": f"{label}/{Path(f).stem}", "agent_id": f"{label}/{r.get('situation_id')}", "chat_history": ch}, ensure_ascii=False) + "\n")
