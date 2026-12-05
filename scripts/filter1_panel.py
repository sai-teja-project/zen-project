"""FILTER-1 panel harness: blind independent judges over stored correctness-1 calls. See registries/evaluation/filter_1.yaml.
The judge sees ONLY the agent system prompt, the tool schemas and the rendered events (customer STT text, delivered agent text, tool calls/results);
never gates, audit, side, plan, fault plan, annotations, reference_text or validation. Results are private (~/zen_experiments/filter1); the repo gets
counts only. Usage: filter1_panel.py manifest | estimate | run --judges opus,deepseek [--limit N] [--ids a,b] | third"""
from __future__ import annotations

import argparse
import asyncio
import glob
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
HOME = Path.home(); EXP = HOME / "zen_experiments/correctness-1"; OUT = HOME / "zen_experiments/filter1"; RES = OUT / "results"
RUBRIC = (REPO / "registries/evaluation/filter_1_rubric.md").read_text()
SOURCES = {"attempt2": "run", "round4": "round4", "round4_rerun007": "round4_rerun007", "final": "final"}
JUDGES = {"opus": {"kind": "opus", "price": (5.0, 25.0)},
          "deepseek": {"kind": "maas", "model": "deepseek-ai/deepseek-v4.1-flash-maas", "price": (1.0, 4.0)},     # ASSUMED prices, conservative; Vertex returns no cost
          "glm": {"kind": "maas", "model": "zai-org/glm-5.2-maas", "price": (1.5, 6.0)}}
CAP = 6.0
CHARS_PER_TOKEN = 2.2        # ASSUMED for Devanagari/Tamil/Latin mixes; the pilot replaces it with measured tokens
OUT_TOKENS = 450


def manifest() -> list[dict]:
    rows = []
    for src, d in SOURCES.items():
        for f in sorted(glob.glob(str(EXP / d / "jobs/*/calls/*.json"))):
            job = f.split("/jobs/")[1].split("/")[0]; c = json.load(open(f)); g = c.get("gates") or {}
            rows.append({"id": f"{src}:{job}", "source": src, "setting": job.split("__")[0], "plan": job.split("__")[1], "file": f,
                         "sha256": hashlib.sha256(Path(f).read_bytes()).hexdigest(), "stored_spotless": not g, "stored_gates": sorted(g)})
    return rows


def render(call_path: str) -> tuple[str, str]:
    from zen.registries.domain import load_tools
    d = json.load(open(call_path)); tr = d["trace"]; ev = tr["events"]
    tools = load_tools(tr.get("domain") or "automotive"); schemas = [{"name": t, **({"schema": tools[t].json_schema()} if t in tools else {})} for t in tr.get("tools", [])]
    L = []
    for e in ev:
        t = e["type"]; i = e["id"]
        if t == "stt_final": L.append(f"{i} CUSTOMER: {e.get('text') or ''}")
        elif t == "agent_generated": L.append(f"{i} AGENT: {e.get('delivered_text') or e.get('raw_text') or ''}")
        elif t == "tool_call": L.append(f"{i} TOOL_CALL {e.get('tool_name')} {json.dumps(e.get('arguments') or {}, ensure_ascii=False)}")
        elif t == "tool_result": L.append(f"{i} TOOL_RESULT {json.dumps(e.get('result'), ensure_ascii=False, default=str)}")
        elif t == "tool_error": L.append(f"{i} TOOL_ERROR {e.get('error')}")
        elif t in ("silence", "no_input"): L.append(f"{i} (customer silent)")
        elif t == "call_ended": L.append(f"{i} CALL ENDED")
    user = ("LANGUAGE OF THE CALL: " + str(tr.get("language")) + "\n\n=== AGENT SYSTEM PROMPT ===\n" + tr["agent_system_prompt"] + "\n\n=== TOOLS ===\n"
            + json.dumps(schemas, ensure_ascii=False) + "\n\n=== CALL ===\n" + "\n".join(L))
    return RUBRIC, user


def parse(txt: str) -> dict | None:
    m = re.search(r"\{.*\}", txt or "", re.S)
    if not m: return None
    try: o = json.loads(m.group(0))
    except Exception: return None
    if not isinstance(o.get("usable"), bool): return None
    o["defects"] = [x for x in (o.get("defects") or []) if isinstance(x, dict)]
    return o


def token() -> str:
    import google.auth
    from google.auth.transport.requests import Request
    cr, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"]); cr.refresh(Request()); return cr.token


def maas_call(model: str, system: str, user: str, tok: str) -> dict:
    from zen.privacy.prod_index import enforce_route; enforce_route("maas:" + model, system, user)         # incident 4: blocking, whole payload
    url = "https://aiplatform.googleapis.com/v1/projects/callzen-experiments/locations/global/endpoints/openapi/chat/completions"
    body = json.dumps({"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}], "max_tokens": 12000, "temperature": 0}).encode()
    req = urllib.request.Request(url, body, {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r: d = json.loads(r.read())
    if str(d.get("model") or "") != model: raise RuntimeError(f"identity mismatch: served {d.get('model')!r}, asked {model!r}")      # identity-guard/2 for the raw-REST judge route
    return d


class Spend:
    def __init__(self): self.v = 0.0; self.lock = asyncio.Lock()
    def add(self, x): self.v += x


async def judge_one(name: str, row: dict, spend: Spend, client, tok: str, ledger) -> dict:
    out = RES / f"{name}__{row['id'].replace(':', '_')}.json"
    if out.exists(): return json.loads(out.read_text())
    if spend.v >= CAP - 0.25: return {"skipped": "cap"}
    system, user = render(row["file"]); cfg = JUDGES[name]; t0 = time.time(); err = None; res = None; pt = ot = 0
    for attempt in range(3):
        try:
            if cfg["kind"] == "opus":
                from zen.providers.base import LLMRequest, Message
                r = await client.complete(LLMRequest(system=system, messages=[Message(role="user", content=user)], tools=[], stage="filter1_judge", max_tokens=1500, metadata={"ref": f"f1-{name}-{row['id']}-{attempt}"}))
                txt = r.text; pt, ot = r.usage.input_tokens, r.usage.output_tokens
            else:
                d = await asyncio.to_thread(maas_call, cfg["model"], system, user, tok); u = d.get("usage") or {}
                txt = ((d.get("choices") or [{}])[0].get("message") or {}).get("content") or ""; pt, ot = u.get("prompt_tokens", 0), u.get("completion_tokens", 0)
            cost = (pt * cfg["price"][0] + ot * cfg["price"][1]) / 1e6; spend.add(cost); res = parse(txt)
            ledger.write(json.dumps({"judge": name, "id": row["id"], "attempt": attempt, "pt": pt, "ot": ot, "usd_assumed": round(cost, 5), "parsed": res is not None}) + "\n"); ledger.flush()
            if res is not None: break
        except Exception as e:                                       # noqa: BLE001
            err = str(e)[:200]; await asyncio.sleep(3)
    rec = {"judge": name, "id": row["id"], "result": res, "error": None if res else (err or "unparseable"), "prompt_tokens": pt, "output_tokens": ot, "seconds": round(time.time() - t0, 1)}
    out.write_text(json.dumps(rec, ensure_ascii=False)); return rec


async def run(judges: list[str], rows: list[dict]) -> None:
    RES.mkdir(parents=True, exist_ok=True); spend = Spend(); tok = token()
    client = None
    if "opus" in judges:
        from zen.providers.base import make_client
        client = make_client("engine-claude-opus", ledger_path=OUT / "api_ledger_opus.jsonl", cache=False)
    sem = asyncio.Semaphore(4); led = open(OUT / "judge_ledger.jsonl", "a")
    async def one(j, r):
        async with sem: return await judge_one(j, r, spend, client, tok, led)
    await asyncio.gather(*[one(j, r) for r in rows for j in judges])
    print("spent (assumed prices)", round(spend.v, 3))


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["manifest", "estimate", "run"]); ap.add_argument("--judges", default="opus,deepseek")
    ap.add_argument("--limit", type=int, default=0); ap.add_argument("--ids", default=""); ap.add_argument("--out"); a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True); rows = manifest()
    if a.cmd == "manifest":
        Path(a.out or OUT / "MANIFEST.json").write_text(json.dumps([{k: v for k, v in r.items() if k != "file"} for r in rows], indent=1)); print(len(rows)); return
    if a.ids: rows = [r for r in rows if r["id"] in a.ids.split(",")]
    if a.limit: rows = rows[:a.limit]
    if a.cmd == "estimate":
        tot = {}
        for r in rows:
            s, u = render(r["file"]); n = (len(s) + len(u)) / CHARS_PER_TOKEN
            for j in a.judges.split(","):
                p = JUDGES[j]["price"]; tot[j] = tot.get(j, 0) + (n * p[0] + OUT_TOKENS * p[1]) / 1e6
        print({k: round(v, 2) for k, v in tot.items()}, "calls", len(rows)); return
    asyncio.run(run(a.judges.split(","), rows))


if __name__ == "__main__":
    main()
