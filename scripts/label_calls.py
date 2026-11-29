import collections, csv, json, os, random, re
from pathlib import Path
from zen.qa import call_labels as C, production_grounding as P
H = Path.home() / "zen_private_prod"
A = [json.loads(x) for x in (H / "auto_sample.jsonl").read_text().splitlines()]
N = [json.loads(x) for x in (H / "interactions-2026-11-20/calls.jsonl").read_text().splitlines()]
role = lambda r: {"u": "user", "user": "user", "customer": "user", "caller": "user", "a": "assistant", "assistant": "assistant", "agent": "assistant"}.get(str(r).lower())
rows = []
for i, c in enumerate(A):
    ms = c["chat_history"]; rows.append(("auto358", i, c["agent_id"], ms, ms[0]["content"] if ms and ms[0]["role"] == "system" else ""))
for i, c in enumerate(N):
    rows.append(("int2462", i, c["agent_id"], [{"role": role(t[0]), "content": t[1]} for t in c["turns"]], ""))
out, fp = [], set()
for src, i, ag, ms, pr in rows:
    if src == "auto358" and P.half(ag) == "heldout": fp.add(P.fingerprint(P.spoken(ms)))
held_agents = {ag for src, _, ag, *_ in rows if src == "auto358" and P.half(ag) == "heldout"}
for src, i, ag, ms, pr in rows:
    u, a = P.spoken(ms), P.spoken([{**m, "content": re.sub(r"<[^>]*>", " ", m["content"])} for m in ms if isinstance(m.get("content"), str)], "assistant")
    l = C.label(" ".join(u + a), pr); held = P.half(ag) == "heldout" if src == "auto358" else (ag in held_agents or P.fingerprint(u) in fp)
    out.append({"source": src, "row": i, "agent": ag, "heldout": held, "user_turns": len(u), **l})
f = H / "call_labels_v1.jsonl"; f.write_text("\n".join(json.dumps(x) for x in out)); os.chmod(f, 0o600)
for s in ("auto358", "int2462"):
    R = [x for x in out if x["source"] == s]; print(s, len(R), dict(collections.Counter(x["domain"] for x in R)), "automotive non-heldout", sum(x["domain"] == "automotive" and not x["heldout"] for x in R), "with >=4 caller turns", sum(x["domain"] == "automotive" and not x["heldout"] and x["user_turns"] >= 4 for x in R), "heldout automotive", sum(x["domain"] == "automotive" and x["heldout"] for x in R), "heldout n", sum(x["heldout"] for x in R), "agents", len({x["agent"] for x in R if x["domain"] == "automotive"}))
    print("  scenarios", collections.Counter(x["scenario"] for x in R if x["domain"] == "automotive" and not x["heldout"]).most_common())
rng = random.Random("spot1"); S = []
by = collections.defaultdict(list)
for x in out:
    if not x["heldout"]: by[(x["domain"], x["scenario"])].append(x)
keys = sorted(by, key=str); [rng.shuffle(by[k]) for k in keys]
while len(S) < 30:
    for k in keys:
        if by[k] and len(S) < 30: S.append(by[k].pop())
p = H / "SPOT_CHECK_30.csv"
with p.open("w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["source", "row", "domain", "scenario", "auto_evidence", "other_evidence", "prompt_evidence", "caller_turns", "owner_domain_ok", "owner_scenario"])
    for x in S: w.writerow([x["source"], x["row"], x["domain"], x["scenario"], *x["evidence"], x["user_turns"], "", ""])
os.chmod(p, 0o600); print("spot", len(S), collections.Counter(x["domain"] for x in S))
