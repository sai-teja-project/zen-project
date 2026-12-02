"""DeepSeek identity canary (owner decision 2026-12-01; cap $0.50). Runs ONLY with ZEN_DEEPSEEK_CANARY_ONLY=1 (the hold's canary gate).

Three independent checks, none relying on the model's self-report:
 (a) routing identity: provider host / model path / deployment id from the proxy's response metadata and headers (canary.probe);
 (b) tokenizer fingerprint: prompt-token DELTAS for 3 fixed strings vs a base string (overhead cancels) must match DeepSeek-V3's
     tokenizer and not Gemma-3's (Gemini-family proxy), both computed locally from tokenizer.json;
 (c) behavioural probe: the model echoes a fixed Tamil string; its OUTPUT token count must match the DeepSeek tokenizer count, not Gemma's.
     No earlier verified DeepSeek baseline exists in this repo, so (c) is compared with the local tokenizers only.
Writes ~/zen_experiments/deepseek-canary/result.json + api_ledger.jsonl. The hold is lifted only if (a), (b) and (c) all pass.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
os.environ["ZEN_DEEPSEEK_CANARY_ONLY"] = "1"
from tokenizers import Tokenizer  # noqa: E402

PROFILE = "litellm-deepseek-v4.1-flash-panel"   # pinned: deepinfra/fp8, allow_fallbacks false (hygiene PINNED_ONLY)
CAP = 0.50
TOK = Path.home() / "zen_dev/tokenizers"
BASE = "Reply with OK."
STRINGS = {"hindi": BASE + " " + "सर्विस बुकिंग कल सुबह दस बजे के लिए कन्फ़र्म कर दीजिए " * 6,
           "tamil": BASE + " " + "நாளைக்கு காலை பத்து மணிக்கு சர்வீஸ் புக்கிங் உறுதி செய்யுங்கள் " * 6,
           "digits": BASE + " " + "0123456789 " * 20}
ECHO = "நாளைக்கு காலை பத்து மணிக்கு சர்வீஸ் புக்கிங் உறுதி செய்யுங்கள் " * 3
TOL = 3


def counts(s: str) -> dict:
    ds = Tokenizer.from_file(str(TOK / "deepseek/tokenizer.json")); gm = Tokenizer.from_file(str(TOK / "gemma/tokenizer.json"))
    return {"deepseek": len(ds.encode(s, add_special_tokens=False).ids), "gemma": len(gm.encode(s, add_special_tokens=False).ids)}


async def main() -> None:
    from zen.providers import canary as CN
    from zen.providers.base import LLMRequest, Message, make_client
    out = Path.home() / "zen_experiments/deepseek-canary"; out.mkdir(parents=True, exist_ok=True); led = out / "api_ledger.jsonl"

    def spent():
        return sum(float(json.loads(l).get("cost_usd") or 0) for l in led.read_text().splitlines()) if led.exists() else 0.0
    res: dict = {"profile": PROFILE, "cap_usd": CAP}
    res["a_identity"] = await CN.probe(PROFILE, led)
    cl = make_client(PROFILE, ledger_path=led, cache=False)

    async def ask(text: str, max_tokens: int = 512):
        if spent() > CAP - 0.05: raise SystemExit("cap reached")
        r = await cl.complete(LLMRequest(system="", messages=[Message(role="user", content=text)], stage="canary", max_tokens=max_tokens,
                                         metadata={"ref": "deepseek-canary"}))
        return r
    base = await ask(BASE); b_in = base.usage.input_tokens; rows = {}
    for k, s in STRINGS.items():
        r = await ask(s); obs = r.usage.input_tokens - b_in
        pred = {m: v - counts(BASE)[m] for m, v in counts(s).items()}
        rows[k] = {"observed_delta": obs, "predicted_delta": pred, "match": "deepseek" if abs(obs - pred["deepseek"]) <= TOL else
                   "gemma" if abs(obs - pred["gemma"]) <= TOL else "neither", "served_model": r.model}
    res["b_tokenizer"] = {"base_input_tokens": b_in, "rows": rows, "pass": all(v["match"] == "deepseek" for v in rows.values())}
    r = await ask("Repeat the following text exactly once and output nothing else:\n" + ECHO, max_tokens=1500)
    pred = counts(ECHO); obs = r.usage.output_tokens; rtk = r.usage.reasoning_tokens or 0
    res["c_behaviour"] = {"probe": "echo a fixed Tamil string; compare OUTPUT tokens", "observed_output_tokens": obs, "reasoning_tokens": rtk,
                          "predicted": pred, "echo_exact": (r.text or "").strip() == ECHO.strip(),
                          "match": "deepseek" if abs(obs - rtk - pred["deepseek"]) <= TOL + 3 else "gemma" if abs(obs - rtk - pred["gemma"]) <= TOL + 3 else "neither",
                          "baseline": "no earlier verified DeepSeek baseline exists; compared with local tokenizers only"}
    res["c_behaviour"]["pass"] = res["c_behaviour"]["match"] == "deepseek"
    a = res["a_identity"]; res["a_pass"] = bool(a.get("passed")) and a.get("served_family") == "deepseek"
    res["spent_usd"] = round(spent(), 5); res["all_pass"] = res["a_pass"] and res["b_tokenizer"]["pass"] and res["c_behaviour"]["pass"]
    (out / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
    print(json.dumps({"a": {k: a.get(k) for k in ("resolved_provider", "api_model_path", "served_model", "served_family", "deployment_id", "passed", "why", "error")},
                      "b": {k: (v["observed_delta"], v["predicted_delta"], v["match"]) for k, v in rows.items()},
                      "c": {k: res["c_behaviour"][k] for k in ("observed_output_tokens", "reasoning_tokens", "predicted", "echo_exact", "match")},
                      "spent": res["spent_usd"], "all_pass": res["all_pass"]}, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())
