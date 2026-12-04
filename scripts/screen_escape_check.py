"""Escape check on the fresh screen calls (pre-registered: registries/evaluation/screen_hydrogen_high.yaml, amendment A1).
kept = no gate fired AND the shadow DeepSeek auditor did not say usable=false. Every kept call gets a blind GLM 5.2 panel verdict (filter_1_rubric.md, Vertex-direct, identity-guarded);
GLM also runs on failed calls while the budget allows. Disagreements (kept but GLM wrong; failed but GLM usable) get an Opus fact-check: 3 votes, sequential, cached route.
Private output: <root>/escape_check/ (quotes the calls); counts and ids only are reported. Usage: screen_escape_check.py list|run|report --root DIR [--cap-usd 1.5]"""
from __future__ import annotations

import argparse
import asyncio
import collections
import glob
import json
import math
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
GLM = "zai-org/glm-5.2-maas"; GLM_PRICE = (1.5, 6.0)          # ASSUMED, Vertex returns no cost


def load_calls(root: Path) -> list[dict]:
    out = []
    for f in sorted(glob.glob(str(root / "jobs/*/calls/*.json"))):
        job = f.split("/jobs/")[1].split("/")[0]; arm = job.split("__")[0]; c = json.loads(Path(f).read_text()); sh = (c.get("side") or {}).get("shadow_auditor") or {}
        gates = c.get("gates") or {}; shadow_bad = sh.get("usable") is False
        out.append({"id": job, "arm": arm, "file": f, "gates": sorted(gates), "gate_failed": bool(gates), "shadow": sh.get("usable"), "shadow_bad": shadow_bad, "kept": (not gates) and not shadow_bad})
    return out


def cp_upper(k: int, n: int, conf: float = 0.90) -> float | None:
    if not n: return None
    if k >= n: return 1.0
    lo, hi = k / n, 1.0
    cdf = lambda p: sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))
    for _ in range(80):
        mid = (lo + hi) / 2
        if cdf(mid) > 1 - conf: lo = mid
        else: hi = mid
    return round(hi, 3)


async def run(root: Path, cap: float) -> None:
    import google.auth
    from google.auth.transport.requests import Request
    from filter1_panel import render, parse
    import filter1_factcheck as FC
    from zen.providers.base import make_client, LLMRequest, Message
    import urllib.request
    OUT = root / "escape_check"; OUT.mkdir(exist_ok=True); calls = load_calls(root); spent = [0.0]; GCAP = cap * 0.75
    cr, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"]); cr.refresh(Request()); tok = cr.token
    rub = (REPO / "registries/evaluation/filter_1_rubric.md").read_text()

    def glm_call(user: str) -> dict:
        body = json.dumps({"model": GLM, "messages": [{"role": "system", "content": rub}, {"role": "user", "content": user}], "max_tokens": 12000, "temperature": 0}).encode()
        req = urllib.request.Request("https://aiplatform.googleapis.com/v1/projects/callzen-experiments/locations/global/endpoints/openapi/chat/completions", body, {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as r: d = json.loads(r.read())
        if str(d.get("model") or "") != GLM: raise RuntimeError(f"identity mismatch: served {d.get('model')!r}")
        return d

    async def judge(c: dict) -> None:
        f = OUT / f"glm__{c['id']}.json"
        if f.exists(): return
        if spent[0] > GCAP: f.write_text(json.dumps({"id": c["id"], "skipped": "budget"})); return
        _, user = render(c["file"]); res = None; err = None
        for att in range(3):
            try:
                d = await asyncio.to_thread(glm_call, user); u = d.get("usage") or {}; spent[0] += (u.get("prompt_tokens", 0) * GLM_PRICE[0] + u.get("completion_tokens", 0) * GLM_PRICE[1]) / 1e6
                res = parse(((d.get("choices") or [{}])[0].get("message") or {}).get("content") or "")
                if res is not None: break
            except Exception as e: err = str(e)[:160]                              # noqa: BLE001
        f.write_text(json.dumps({"id": c["id"], "result": res, "error": None if res else (err or "unparseable")}, ensure_ascii=False))

    order = [c for c in calls if c["kept"]] + [c for c in calls if not c["kept"]]
    sem = asyncio.Semaphore(4)
    async def guarded(c):
        async with sem: await judge(c)
    await asyncio.gather(*[guarded(c) for c in order])
    res = {}
    for c in calls:
        d = json.loads((OUT / f"glm__{c['id']}.json").read_text()); res[c["id"]] = d
    # ---- fact-check disagreements (Opus, cached, 3 votes sequential)
    client = make_client("engine-claude-opus-cached", ledger_path=OUT / "api_ledger_opus.jsonl", cache=False); fspend = [0.0]; FCAP = cap - GCAP + (GCAP - spent[0])
    dis = [c for c in calls if (res[c["id"]].get("result") and ((c["kept"] and not res[c["id"]]["result"]["usable"]) or ((not c["kept"]) and res[c["id"]]["result"]["usable"])))]
    results = {"glm": {c["id"]: {"result": res[c["id"]].get("result")} for c in calls}}

    async def fact(c):
        row = {"id": c["id"], "stored_spotless": c["kept"]}; call = json.loads(Path(c["file"]).read_text())
        if not c["kept"] and c["shadow_bad"] and not c["gate_failed"]:           # failed only by the shadow auditor: its claims are the shadow defects
            cl = [f"[{', '.join(d.get('turn_ids') or [])}] {d.get('kind')}: {d.get('reason')}" for d in ((call.get("side") or {}).get("shadow_auditor") or {}).get("defects") or []]
        else: cl = FC.claims_for(row, call, results)
        if not cl: return
        _, user = render(c["file"]); static = FC.SYS + "\n\n" + user; ask = "=== CLAIMS ===\n" + "\n".join(f"C{i + 1}. {x}" for i, x in enumerate(cl)) + "\n\nGive your verdicts now."
        from zen.privacy.prod_index import check_request
        guarded = bool(check_request(LLMRequest(system=static, messages=[Message(role="user", content=ask)], tools=[], stage="screen_escape_factcheck", max_tokens=5, metadata={})))
        if guarded:                                                 # a model-written line in this call matches a production string (>5 words): the guard refuses injected text, so the call goes in the USER message
            static, ask = FC.SYS, user + "\n\n" + ask                # (privacy-guard/2: model-written call content is logged, not blocked); uncached for this call; recorded in the report
        (OUT / f"guarded__{c['id']}.json").write_text(json.dumps({"id": c["id"], "transcript_in_user_message": guarded}))
        for v in (1, 2, 3):
            f = OUT / f"fact__{c['id']}__v{v}.json"
            if f.exists(): continue
            if fspend[0] > FCAP: return
            o = None
            for att in range(3):
                x = await client.complete(LLMRequest(system=static, messages=[Message(role="user", content=ask)], tools=[], stage="screen_escape_factcheck", max_tokens=2000, stable_prefix=len(static) if not guarded else None, metadata={"ref": f"sec-{c['id']}-{v}-{att}"}))
                fspend[0] += x.usage.cost_usd; m = re.search(r"\{.*\}", x.text or "", re.S)
                try: o = json.loads(m.group(0)); assert isinstance(o["claims"], list); break
                except Exception: o = None
            f.write_text(json.dumps({"id": c["id"], "vote": v, "result": o}, ensure_ascii=False))
    await asyncio.gather(*[fact(c) for c in dis])
    print("escape check spent: GLM (assumed prices)", round(spent[0], 3), "fact-check (true cached)", round(fspend[0], 3), "disagreements", len(dis))


def report(root: Path) -> dict:
    OUT = root / "escape_check"; calls = load_calls(root); res = {c["id"]: json.loads((OUT / f"glm__{c['id']}.json").read_text()) for c in calls if (OUT / f"glm__{c['id']}.json").exists()}
    votes = collections.defaultdict(dict)
    for f in OUT.glob("fact__*__v*.json"):
        d = json.loads(f.read_text())
        if d.get("result"): votes[d["id"]][d["vote"]] = d["result"]["claims"]

    def real(cid: str) -> bool | None:
        v = votes.get(cid)
        if not v: return None
        n = max(len(x) for x in v.values())
        for i in range(n):
            vs = [x[i]["verdict"] for x in v.values() if i < len(x)]
            if vs.count("real_error") >= 2: return True
        return False
    out = {}
    for arm in sorted({c["arm"] for c in calls}):
        A = [c for c in calls if c["arm"] == arm]; kept = [c for c in A if c["kept"]]; judged = [c for c in kept if (res.get(c["id"]) or {}).get("result")]
        wrong = [c for c in judged if not res[c["id"]]["result"]["usable"]]; esc = [c for c in wrong if real(c["id"])]
        fails = [c for c in A if not c["kept"]]; fj = [c for c in fails if (res.get(c["id"]) or {}).get("result")]; fu = [c for c in fj if res[c["id"]]["result"]["usable"]]; ffc = [c for c in fu if real(c["id"]) is False]
        out[arm] = {"calls": len(A), "kept": len(kept), "failed_by_gates": sum(c["gate_failed"] for c in A), "failed_by_shadow_only": sum(c["shadow_bad"] and not c["gate_failed"] for c in A), "shadow_unavailable": sum(c["shadow"] is None for c in A),
                    "kept_judged_by_glm": len(judged), "glm_says_wrong_raw": len(wrong), "escapes_fact_checked": len(esc), "escape_rate_of_kept": round(len(esc) / len(judged), 3) if judged else None, "escape_ub90": cp_upper(len(esc), len(judged)),
                    "raw_glm_wrong_rate": round(len(wrong) / len(judged), 3) if judged else None, "failed_judged_by_glm": len(fj), "failed_but_glm_usable": len(fu), "false_fails_fact_checked_not_an_error": len(ffc), "false_fails_unchecked": len(fails) - len(fj),
                    "escape_ids": [c["id"] for c in esc]}
    (OUT / "ESCAPE_CHECK.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1)); return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["list", "run", "report"]); ap.add_argument("--root", required=True); ap.add_argument("--cap-usd", type=float, default=1.5); a = ap.parse_args(); r = Path(a.root).expanduser()
    if a.cmd == "list": print(collections.Counter((c["arm"], "kept" if c["kept"] else "not kept") for c in load_calls(r)))
    elif a.cmd == "run": asyncio.run(run(r, a.cap_usd))
    else: report(r)
