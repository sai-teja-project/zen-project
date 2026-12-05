"""third-family canary RE-RUN (amendment A8, pre-registered; differences between strings, one region). Standalone: not a provider profile, so no pipeline code can use the route before
the owner approves. Stores full responses and a ledger. Cap $0.50; prices ASSUMED (amendment A7)."""
from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import google.auth
from google.auth.transport.requests import Request
from tokenizers import Tokenizer

REPO = Path(__file__).resolve().parents[1]
OUT = Path.home() / "zen_experiments/screen-s1/gptoss-canary"   # counts against the screening cap
MODEL = "openai/gpt-oss-120b-maas"
URL = "https://us-central1-aiplatform.googleapis.com/v1/projects/callzen-experiments/locations/us-central1/endpoints/openapi/chat/completions"
PRICE = (0.15, 0.60)
CAP = 0.50
BASE = "Reply with OK."
STRINGS = {"hindi": BASE + " " + "सर्विस बुकिंग कल सुबह दस बजे के लिए कन्फ़र्म कर दीजिए " * 6,
           "tamil": BASE + " " + "நாளைக்கு காலை பத்து மணிக்கு சர்வீஸ் புக்கிங் உறுதி செய்யுங்கள் " * 6,
           "digits": BASE + " " + "0123456789 " * 20}
ECHOES = {"e1": "कल दोपहर तीन बजे गाड़ी वर्कशॉप से मिल जाएगी, बिल काउंटर पर रहेगा।",
          "e2": "திங்கட்கிழமை காலை ஒன்பது மணிக்கு ஓட்டுநர் வண்டியை எடுத்துச் செல்வார்.",
          "e3": "Job 77310-42 closed 03/01; balance Rs 2,185 due at delivery."}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True); led = OUT / "api_ledger.jsonl"
    cr, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"]); cr.refresh(Request())
    tok = Tokenizer.from_file(str(Path.home() / "zen_dev/tokenizers/gptoss/tokenizer.json"))
    n = lambda s: len(tok.encode(s, add_special_tokens=False).ids)
    spent = [0.0]

    def call(ref: str, text: str, max_tokens: int) -> dict:
        if spent[0] > CAP - 0.05: raise SystemExit("cap reached")
        body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": text}], "temperature": 0, "max_tokens": max_tokens, "reasoning_effort": "low"}).encode()
        from zen.privacy.prod_index import enforce_route; enforce_route("canary:maas", text)
        req = urllib.request.Request(URL, data=body, headers={"Authorization": "Bearer " + cr.token, "Content-Type": "application/json"})
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=120) as r: d = json.load(r)
        except urllib.error.HTTPError as e:
            d = {"error": e.code, "body": e.read()[:600].decode(errors="replace")}
        u = d.get("usage") or {}; cost = (u.get("prompt_tokens", 0) * PRICE[0] + u.get("completion_tokens", 0) * PRICE[1]) / 1e6
        spent[0] += cost
        (OUT / f"resp_{ref}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
        with open(led, "a") as f:
            f.write(json.dumps({"ref": ref, "model": MODEL, "input_tokens": u.get("prompt_tokens"), "output_tokens": u.get("completion_tokens"),
                                "cost_usd": cost, "cost_basis": "ASSUMED", "latency_s": round(time.time() - t0, 2), "error": d.get("error")}) + "\n")
        if "error" in d: raise SystemExit(f"{ref}: HTTP {d['error']} {d['body'][:300]}")
        return d

    pre = (REPO / "docs/amendments/2026-12-01-m-meta-A8-third-family-canary-rerun-preregistration.md").read_bytes()
    res: dict = {"model": MODEL, "endpoint": "vertex openapi (global)", "preregistration_sha256": hashlib.sha256(pre).hexdigest()[:16]}
    base = call("base", BASE, 8)
    res["a_routing"] = {"response_model": base.get("model"), "pass": "gpt-oss" in str(base.get("model", "")).lower()}
    got = {k: call(k, s_, 8)["usage"]["prompt_tokens"] for k, s_ in STRINGS.items()}
    rows = {name: {"observed": got["hindi"] - got[other], "predicted_gptoss": want, "ok": abs(got["hindi"] - got[other] - want) <= 3}
            for name, other, want in (("hindi_minus_tamil", "tamil", 12), ("hindi_minus_digits", "digits", 20))}
    res["b_tokenizer"] = {"prompt_tokens": got, "rows": rows, "pass": all(v["ok"] for v in rows.values())}
    ec = {}
    for k, s_ in ECHOES.items():
        d = call(k, "Repeat the following text exactly once and output nothing else:\n" + s_, 800)
        msg = d["choices"][0]["message"]; text = msg.get("content") or ""; reas = msg.get("reasoning_content") or msg.get("reasoning") or ""
        u = d["usage"]; obs = u["completion_tokens"]; billed = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
        ec[k] = {"echo_exact": text.strip() == s_, "completion_tokens": obs, "tok_content": n(text), "tok_reasoning": n(reas),
                 "reasoning_text_present": bool(reas), "billed_reasoning_tokens": billed, "overhead": obs - n(text) - n(reas)}
    ov = [v["overhead"] for v in ec.values()]
    ok = all(0 <= o <= 30 for o in ov) and max(ov) - min(ov) <= 6
    res["c_completion"] = {"rows": ec, "overheads": ov, "pass": ok,
                           "inconclusive": not ok and any(not v["reasoning_text_present"] and (v["billed_reasoning_tokens"] or 0) > 0 for v in ec.values())}
    res["all_pass"] = res["a_routing"]["pass"] and res["b_tokenizer"]["pass"] and res["c_completion"]["pass"]
    res["spent_usd_assumed"] = round(spent[0], 6)
    (OUT / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
