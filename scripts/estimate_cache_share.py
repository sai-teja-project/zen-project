"""Offline estimate of the cached-read share under cache-layout/1 from stored payloads. No requests, no text printed.
Token counts per request come from the ledger, split by character share; tool-schema tokens are unknown per request and
therefore counted as uncached (conservative: Anthropic caches tools ahead of system).
Usage: estimate_cache_share.py <run dir> [n calls]"""
import json, os, sys
from pathlib import Path

from zen.providers.costs import rows
from zen.simulation.engine import NOTES_MARK

d = Path(sys.argv[1]); n = int(sys.argv[2]) if len(sys.argv) > 2 else 3
led = {}
for r in rows(d / "api_ledger.jsonl"):
    led.setdefault(r["ref"], []).append(r)
out = {}
for f in sorted(d.glob("SYN-*__C__a1.json"))[:n]:
    P = json.loads(f.read_text())["payloads"]
    for st in ("customer_turn", "agent_turn", "customer_listen"):
        X = [p for p in P if p["stage"] == st and p["ref"] in led]
        cp = len(os.path.commonprefix([p["system"] for p in X])) if X else 0
        for i, p in enumerate(X):
            s = p["system"]; k = s.index(NOTES_MARK) if st == "customer_turn" else len(s) if st == "customer_listen" else cp
            tot = len(s) + len(json.dumps(p["messages"], ensure_ascii=False)); inp = led[p["ref"]][0]["input_tokens"]
            o = out.setdefault(st, {"requests": 0, "input": 0, "read": 0, "write": 0, "old_read": 0, "old_write": 0})
            o["requests"] += 1; o["input"] += inp; o["old_read"] += led[p["ref"]][0]["cached_tokens"]; o["old_write"] += led[p["ref"]][0]["cache_write_tokens"]
            o["read" if i else "write"] += round(inp * k / tot)
for st, o in out.items():
    cost = lambda r, w: (o["input"] - r - w) * 2 / 1e6 + r * .1 / 1e6 + w * 2.5 / 1e6
    o.update(read_share=round(o["read"] / o["input"], 3), old_read_share=round(o["old_read"] / o["input"], 3),
             input_usd=round(cost(o["read"], o["write"]), 4), old_input_usd=round(cost(o["old_read"], o["old_write"]), 4))
print(json.dumps({"calls": n, "stages": out}, indent=1))
