"""FILTER-1 item 3: semantic repeat check (LLM rule, DeepSeek V4.1 Vertex-direct, agent+customer lines only, no tools/system prompt). Flags an AGENT line that repeats the MEANING of an
earlier agent line (same offer / question / information) with no new reason. Output stays private (~/zen_experiments/filter1/semrepeat); counts only reach the repo."""
import json, re, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
OUT = Path.home() / "zen_experiments/filter1/semrepeat"
SYS = ("You check ONE phone call between a customer and a car-dealership voice agent (Hindi/Tamil, code-mixed) for one defect: an AGENT line that repeats the MEANING of an earlier AGENT line "
       "(the same offer, the same question, the same information or the same closing line) although nothing new gave a reason to say it again. NOT a defect: repeating because the customer asked again, "
       "did not hear or understand, corrected something, or because the information changed; a short acknowledgement; a read-back the customer asked for. "
       "Reply with ONLY JSON: {\"repeat\": true|false, \"turn_ids\": [\"E12\"]} (the later, repeating agent line ids).")
JP = 300      # price assumption for cost reporting only: $1/$4 per Mtok (ASSUMED)


def render(call: dict) -> str:
    L = []
    for e in call["trace"]["events"]:
        if e["type"] == "stt_final": L.append(f"{e['id']} CUSTOMER: {e.get('text') or ''}")
        elif e["type"] == "agent_generated": L.append(f"{e['id']} AGENT: {e.get('delivered_text') or e.get('raw_text') or ''}")
    return "\n".join(L)


def main():
    from filter1_panel import manifest, maas_call, token
    OUT.mkdir(parents=True, exist_ok=True); tok = token(); spent = 0.0; res = {}
    for m in manifest():
        f = OUT / (m["id"].replace(":", "_") + ".json")
        if f.exists(): res[m["id"]] = json.loads(f.read_text()); continue
        call = json.loads(Path(m["file"]).read_text()); d = maas_call("deepseek-ai/deepseek-v4.1-flash-maas", SYS, render(call), tok); u = d.get("usage") or {}
        spent += (u.get("prompt_tokens", 0) * 1 + u.get("completion_tokens", 0) * 4) / 1e6
        txt = ((d.get("choices") or [{}])[0].get("message") or {}).get("content") or ""; mm = re.search(r"\{.*\}", txt, re.S)
        try: o = json.loads(mm.group(0)); o = {"repeat": bool(o["repeat"]), "turn_ids": o.get("turn_ids") or []}
        except Exception: o = {"repeat": None, "turn_ids": []}
        f.write_text(json.dumps(o)); res[m["id"]] = o
    print("spent (assumed prices)", round(spent, 3), "calls", len(res), "unparsed", sum(1 for v in res.values() if v["repeat"] is None))


if __name__ == "__main__":
    main()
