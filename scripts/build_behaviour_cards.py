"""Behaviour card from the generation half only, by call phase (code-measured; no scenario split until calls are labelled)."""
import json
from pathlib import Path
import yaml
from zen.qa import production_grounding as P
H = Path.home() / "zen_private_prod"
load = lambda f: [json.loads(x) for x in (H / f).read_text().splitlines()]
A, N = load("auto_sample.jsonl"), load("interactions-2026-11-20/calls.jsonl")
U = lambda r: "user" if str(r).lower() in ("u", "user", "customer", "caller") else "assistant"
msgs = lambda x: A[x["row"]]["chat_history"] if x["source"] == "auto358" else [{"role": U(t[0]), "content": t[1]} for t in N[x["row"]]["turns"]]
user = lambda x: P.spoken(msgs(x))
LAB = load("call_labels_v1.jsonl")
held = {P.fingerprint(user(x)) for x in LAB if x["source"] == "auto358" and P.half(x["agent"]) == "heldout"}
gen = [x for x in LAB if x["domain"] == "automotive" and not x["heldout"] and len(user(x)) >= 4]
over = [x for x in gen if P.fingerprint(user(x)) in held]; gen = [x for x in gen if x not in over]
by = {}
for c in gen:
    u = user(c)
    for p, t in zip(P.phases(len(u)), u):
        by.setdefault(p, []).append(t)
card = {"version": P.VERSION, "scope": "calls labelled automotive by code (call-labels/1, not spot-checked), generation half, all scenarios pooled", "calls": len(gen), "dropped_same_as_heldout": len(over),
        "phases": {p: P.rates(t) for p, t in by.items() if len(t) >= P.MIN_N},
        "limits": "romanised recogniser text; keyword rates are coarse; temperament, people present, interruptions and side talk are not measurable this way"}
bad = P.reject(card); assert not bad, bad
Path("registries/grounding/behaviour_pooled_v2.yaml").write_text(yaml.safe_dump(card, sort_keys=False))
for p, r in card["phases"].items(): print(p, {k: v for k, v in r.items() if k != "length_buckets"})
print(len(gen), "dropped", len(over))
ov = {}
for f, k in (("balanced_good_calls.jsonl", "turns"), ("interactions-2026-11-20/calls.jsonl", "turns"), ("good_calls/good_calls.jsonl", "turns"), ("agent_sample.jsonl", "chat_history")):
    n = m = 0
    for x in (Path.home() / "zen_private_prod" / f).read_text().splitlines():
        o = json.loads(x); n += 1
        u = [str(t.get("content") or t.get("text") or "") for t in o[k] if isinstance(t, dict) and str(t.get("role") or t.get("speaker") or "").lower() in ("user", "customer", "caller")]
        m += bool(u) and P.fingerprint(u) in held
    ov[f] = (n, m)
print("held-out calls also present in other sources (calls, matches):", ov)
