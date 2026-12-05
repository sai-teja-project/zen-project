"""Model reachability + identity canary for the Gemini 4 family (agent candidates) and the FILTER-1 judge candidates (Vertex-direct
DeepSeek / GLM). Standalone (not a provider profile). Synthetic prompts only; no conversation text. Hard cap $0.50, prices ASSUMED.
Output: docs/inventory/MODEL_CANARY_2026-12-04.json"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import google.auth
from google.auth.transport.requests import Request

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "docs/inventory/MODEL_CANARY_2026-12-04.json"
LEDGER = Path.home() / "zen_experiments/filter1_canary_ledger.jsonl"
PROJ = "callzen-experiments"
CAP = 0.50
PRICE = {"gemini-4-neon": (0.75, 3.75), "gemini-4-hydrogen": (0.75, 3.75), "gemini-4-carbon": (2.0, 12.0), "gemini-4-argon": (2.0, 12.0),
         "deepseek": (1.0, 4.0), "glm": (1.5, 6.0)}            # ASSUMED, conservative; Vertex returns no cost
PROMPT = "A train leaves at 9:40 and the trip takes 2 h 35 min with a 15 min stop. When does it arrive? Reply with the time only."
FILLER = ("The workshop opens at nine and closes at six, and every booking needs a registration number, a preferred slot and a contact number. " * 160)
TOOL = {"functionDeclarations": [{"name": "get_slot", "description": "Look up a service slot", "parameters": {"type": "object", "properties": {"day": {"type": "string"}}, "required": ["day"]}}]}
spent = [0.0]


def tok() -> str:
    cr, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"]); cr.refresh(Request()); return cr.token


def post(url: str, body: dict, t: str) -> tuple[int, dict]:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src")); from zen.privacy.prod_index import enforce_route; enforce_route("canary:maas", json.dumps(body, ensure_ascii=False))
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Authorization": f"Bearer {t}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r: return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        try: d = json.loads(e.read())
        except Exception: d = {}
        return e.code, d


def cost(model_key: str, pt: int, ot: int) -> float:
    i, o = PRICE[model_key]; return (pt * i + ot * o) / 1e6


def log(row: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a") as f: f.write(json.dumps(row) + "\n")


def gem(model: str, t: str, level: str, text: str, system: str | None = None, tools: bool = False, maxtok: int = 3000) -> dict:
    if spent[0] > CAP - 0.05: raise SystemExit("cap reached")
    body = {"contents": [{"role": "user", "parts": [{"text": text}]}], "generationConfig": {"maxOutputTokens": maxtok, "thinkingConfig": {"thinkingLevel": level}}}
    if system: body["systemInstruction"] = {"parts": [{"text": system}]}
    if tools: body["tools"] = [TOOL]
    url = f"https://aiplatform.googleapis.com/v1/projects/{PROJ}/locations/global/publishers/google/models/{model}:generateContent"
    t0 = time.time(); code, d = post(url, body, t); u = d.get("usageMetadata") or {}
    c = (d.get("candidates") or [{}])[0]; parts = (c.get("content") or {}).get("parts") or []
    pt, ot = u.get("promptTokenCount", 0), (u.get("candidatesTokenCount", 0) or 0) + (u.get("thoughtsTokenCount", 0) or 0)
    spent[0] += cost(model, pt, ot)
    row = {"model": model, "level": level, "http": code, "served": d.get("modelVersion"), "prompt_tokens": pt, "output_tokens": u.get("candidatesTokenCount"),
           "thought_tokens": u.get("thoughtsTokenCount"), "cached_tokens": u.get("cachedContentTokenCount"), "finish": c.get("finishReason"),
           "answer_len": sum(len(p.get("text", "")) for p in parts if not p.get("thought")), "function_call": any("functionCall" in p for p in parts),
           "latency_s": round(time.time() - t0, 1), "error": (d.get("error") or {}).get("message", "")[:160] if code != 200 else None}
    log(row); return row


def maas(model: str, key: str, t: str, text: str, maxtok: int = 600) -> dict:
    url = f"https://aiplatform.googleapis.com/v1/projects/{PROJ}/locations/global/endpoints/openapi/chat/completions"
    t0 = time.time(); code, d = post(url, {"model": model, "messages": [{"role": "user", "content": text}], "max_tokens": maxtok, "temperature": 0}, t)
    u = d.get("usage") or {}; pt, ot = u.get("prompt_tokens", 0), u.get("completion_tokens", 0); spent[0] += cost(key, pt, ot)
    ch = (d.get("choices") or [{}])[0]
    row = {"model": model, "http": code, "served": d.get("model"), "prompt_tokens": pt, "completion_tokens": ot, "reasoning_tokens": ((u.get("completion_tokens_details") or {}).get("reasoning_tokens")),
           "finish": ch.get("finish_reason"), "latency_s": round(time.time() - t0, 1), "error": (d.get("error") or {}).get("message", "")[:160] if code != 200 else None}
    log(row); return row


def main() -> None:
    t = tok(); res: dict = {"date": "2026-12-04", "prices_assumed": PRICE, "cap_usd": CAP, "gemini": {}, "judges": {}}
    for m in ["gemini-4-neon", "gemini-4-hydrogen", "gemini-4-carbon", "gemini-4-argon"]:
        r = {"levels": [gem(m, t, lv, PROMPT) for lv in ("LOW", "MEDIUM", "HIGH")]}
        r["tool_call_low"] = gem(m, t, "LOW", "Please look up the service slot for Friday.", tools=True, maxtok=800)
        a = gem(m, t, "LOW", "Reply with OK.", system=FILLER, maxtok=200); time.sleep(3); b = gem(m, t, "LOW", "Reply with OK.", system=FILLER, maxtok=200)
        r["cache_probe"] = {"first": {k: a[k] for k in ("http", "prompt_tokens", "cached_tokens")}, "second": {k: b[k] for k in ("http", "prompt_tokens", "cached_tokens")}}
        res["gemini"][m] = r
    for key, m in [("deepseek", "deepseek-ai/deepseek-v4.1-flash-maas"), ("glm", "zai-org/glm-5.2-maas")]:
        short = "Reply with OK."; long = short + " " + "सर्विस बुकिंग कल सुबह दस बजे के लिए कन्फ़र्म कर दीजिए " * 6
        a, b = maas(m, key, t, short, 600), maas(m, key, t, long, 600)
        res["judges"][m] = {"short": a, "hindi_long": b, "prompt_token_delta": b["prompt_tokens"] - a["prompt_tokens"], "reasoning_probe": maas(m, key, t, PROMPT, 1500)}
    res["spent_usd_assumed_prices"] = round(spent[0], 4); OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False)); print("spent (assumed prices)", round(spent[0], 4))


if __name__ == "__main__":
    main()
