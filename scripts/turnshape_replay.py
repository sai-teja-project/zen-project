"""Root-cause replay for customer turn length (2026-11-20). Frozen Q2 customer_turn contexts (exact stored payloads),
no new conversations. Variants:
  json      the stored request as-is (JSON with state_update first, then utterance): resample control
  speech    same context, but the output is ONLY the words spoken aloud (notes stay as read-only memory in the system
            prompt; note-taking would be a separate call in the engine)
Models: sonnet, gemini-3.7-flash, glm-5p3-flash, minimax-m3 (Opus excluded). Every request/response persisted.
Usage: python scripts/turnshape_replay.py <out_dir> [max_contexts]"""
import asyncio, glob, json, os, re, statistics as st, sys, time
from pathlib import Path

import httpx

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 40
URL, KEY = os.environ["LITELLM_BASE_URL"].rstrip("/"), os.environ["LITELLM_API_KEY"]
MODELS = {"sonnet": "claude-sonnet-anthropic", "gemini": "gemini-3.7-flash"}   # glm/minimax fell back to gemini-3.6 on the proxy (unavailable)
WRITER_HEAD = ("You write the CALLER's lines in a realistic transcript of a real Indian phone call with a business's voice "
               "agent. Real callers on the phone mostly answer just what was asked, often in a few words; they speak longer only "
               "when they have something of their own to say. Everything below describes the caller privately (only you know "
               "it); the caller cannot see the agent's systems.\n\n")
WRITER_TAIL = ("\n\nOUTPUT: the caller's next line exactly as it would appear in the transcript (only the spoken words; [silence] "
               "if they say nothing; [hang up] if they end the call).")
LOOK_TAIL = ("\n\nFOR THIS TASK IGNORE THE JSON OUTPUT FORMAT ABOVE. Write how this call most plausibly continues for the next "
             "FOUR lines of the transcript, alternating, starting with the caller: 'caller: ...', 'agent: ...', 'caller: ...', "
             "'agent: ...'. The agent lines are only your guess (you do not know the agent's systems). Plain transcript lines only.")
SPEECH = ("\n\nOUTPUT FOR THIS TURN: reply with ONLY the exact words you say aloud now, nothing else (no JSON, no notes, no "
          "quotes). If you stay silent write [silence]; if you hang up write [hang up] after any last words.")
E = Path.home() / "zen_experiments"
VARIANTS = tuple((os.environ.get("TS_VARIANTS") or "json,speech").split(","))


def contexts():
    cs = []
    first = os.environ.get("TS_FIRST") == "1"
    for f in sorted(glob.glob(str(E / "screening-q[12]*/S*__C__a*.json"))):
        if "mock" in f:
            continue
        r = json.loads(Path(f).read_text())
        for p in r.get("payloads") or []:
            if p.get("stage") == "customer_turn" and (not first or not any(m["role"] == "assistant" for m in p["messages"])):
                cs.append({"id": f"{Path(f).parent.name}/{Path(f).stem}#{p.get('ref')}", "system": p["system"], "messages": p["messages"]})
    step = max(1, len(cs) // N)
    return cs[::step][:N]


def utter(text, variant):
    if variant == "plan":
        variant = "json"
    if variant == "lookahead":
        m = re.search(r"(?im)^\s*\**(?:caller|customer)\**\s*:\s*(.+)$", text or "")
        if not m:
            return None
        t = m.group(1).strip()
        return "" if t.startswith("[silence]") else re.sub(r"\[hang up\]", "", t).strip()
    if variant == "json":
        m = re.search(r'"utterance"\s*:\s*"((?:[^"\\]|\\.)*)"', text or "")
        return json.loads('"' + m.group(1) + '"') if m else None
    t = (text or "").strip().strip('"')
    return "" if t.startswith("[silence]") else re.sub(r"\[hang up\]", "", t).strip()


async def call(cl, model, system, messages):
    t0 = time.time()
    r = await cl.post(f"{URL}/chat/completions", headers={"Authorization": f"Bearer {KEY}"}, timeout=180,
                      json={"model": model, "max_tokens": 4000, "messages": [{"role": "system", "content": system}] + messages})
    d = r.json()
    return {"text": ((d.get("choices") or [{}])[0].get("message") or {}).get("content"), "served": d.get("model"),
            "usage": d.get("usage"), "status": r.status_code, "ms": int(1000 * (time.time() - t0))}


async def main():
    cs = contexts(); (out / "CONTEXTS.json").write_text(json.dumps([c["id"] for c in cs], indent=1))
    done = {(x["id"], x["cfg"]) for x in map(json.loads, (out / "results.jsonl").read_text().splitlines())} if (out / "results.jsonl").exists() else set()
    sem = asyncio.Semaphore(6)
    async with httpx.AsyncClient() as cl:
        async def one(c, mname, variant):
            cfg = f"{mname}|{variant}"
            if (c["id"], cfg) in done:
                return
            async with sem:
                if variant == "plan":
                    from zen.simulation.dialogue_acts import TurnPlanner, render
                    last = next((m["content"] for m in reversed(c["messages"]) if m["role"] == "user"), "")
                    na = sum(1 for m in c["messages"] if m["role"] == "user")
                    sysp = c["system"] + "\n\n" + render(TurnPlanner(str(Path(__file__).resolve().parents[1] / "registries/behaviour/dialogue_act_model_v1.json"), c["id"]).plan(last, max(0, na - 1)))
                else:
                  sysp = (WRITER_HEAD + c["system"] + LOOK_TAIL if variant == "lookahead" else
                        c["system"] + (SPEECH if variant == "speech" else "") if variant != "writer" else WRITER_HEAD + c["system"] + WRITER_TAIL)
                try:
                    res = await call(cl, MODELS[mname], sysp, c["messages"])
                except Exception as e:  # noqa: BLE001
                    res = {"text": None, "error": f"{type(e).__name__}: {e}"[:200]}
                u = utter(res.get("text"), variant)
                row = {"id": c["id"], "cfg": cfg, **res, "utterance": u, "words": len(u.split()) if u is not None else None}
                with open(out / "results.jsonl", "a", encoding="utf-8") as fh:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        await asyncio.gather(*(one(c, m, v) for c in cs for m in MODELS for v in VARIANTS
                               ))
    rows = [json.loads(l) for l in (out / "results.jsonl").read_text().splitlines()]
    summ = {}
    for cfg in sorted({r["cfg"] for r in rows}):
        w = [r["words"] for r in rows if r["cfg"] == cfg and r["words"] is not None]
        bad = sum(1 for r in rows if r["cfg"] == cfg and r["words"] is None)
        tok = [((r.get("usage") or {}).get("prompt_tokens", 0), (r.get("usage") or {}).get("completion_tokens", 0)) for r in rows if r["cfg"] == cfg]
        summ[cfg] = {"n": len(w), "invalid": bad, "median_words": st.median(w) if w else None, "share_le3": round(sum(1 for x in w if x <= 3) / len(w), 3) if w else None,
                     "p90": sorted(w)[int(.9 * (len(w) - 1))] if w else None, "in_tokens": sum(a for a, _ in tok), "out_tokens": sum(b for _, b in tok),
                     "served": sorted({r.get("served") for r in rows if r["cfg"] == cfg} - {None})}
    (out / "SUMMARY.json").write_text(json.dumps(summ, indent=1)); print(json.dumps(summ, indent=1))

asyncio.run(main())
