"""blind-preference/1 (owner, 2026-11-27): blind pairwise AI preference, new calls vs old calls. The judge family differs from the
author's (author: Claude Sonnet; judge: Gemini). Pairs are matched by language (then direction), order randomised by hash, no
labels, no plan, no gate data: the judge sees only the two transcripts (caller as SAID, agent text, tool calls by name).
Refuses to run without the spend governor (ZEN_SPEND_CAP_USD, ZEN_BUDGET_LEDGER_DIRS).
Usage: blind_preference.py <new_run_dir> <old_run_dir> <out_dir> [--old-rescore rescore.json]"""
import argparse, asyncio, glob, hashlib, json, os, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.providers import governor
if not governor.enabled():
    sys.exit("refusing to run: ZEN_SPEND_CAP_USD and ZEN_BUDGET_LEDGER_DIRS must be set")
from zen.providers.base import LLMRequest, Message, make_client

JUDGE = os.environ.get("ZEN_BLIND_JUDGE", "litellm-gemini-3.7-flash")
JUDGES = [j for j in os.environ.get("ZEN_BLIND_JUDGES", JUDGE).split(",") if j]   # zen-v3: several judges; a pair counts only if ALL agree   # fix 9: Neon (MEDIUM) when it passed A1
SYS = ("You compare two phone calls between an Indian car dealership's voice agent and a customer (Hindi or Tamil, code-mixed). "
       "Which call reads more like a REAL call? Judge only realism: does the caller behave like a real person with their own reason; do "
       "moments (mishearings, interruptions, waits, errors) arise naturally from the story or feel forced; is the agent's speech natural "
       "spoken style. Ignore which call is longer. Return ONLY JSON: {\"winner\": \"A\" | \"B\" | \"tie\", \"reason\": \"<under 30 words>\"}")


def transcript(d):
    L = []
    for t in (d.get("side") or {}).get("final_turns") or []:
        sp = t.get("speaker")
        if sp == "agent": L.append("AGENT: " + re.sub(r"<end_call\s*/>", "", t.get("text") or "").strip())
        elif sp == "customer": L.append("CUSTOMER: " + ("(silence)" if t.get("mode") == "silent" else (t.get("said") or " ... ".join(t.get("fragments") or []))))
        elif sp == "agent_tool": L.append(f"[agent uses {t.get('name')}]")
    return "\n".join(L)


def accepted(run, rescore=None):
    out = []
    rs = json.load(open(rescore)) if rescore else None
    for f in sorted(glob.glob(str(Path(run) / "calls/*.json"))):
        d = json.load(open(f))
        ok = (not rs[d["plan"]["plan_id"]]["after"]) if rs and d["plan"]["plan_id"] in rs else not d.get("gates")
        if ok: out.append(d)
    return out


async def main(a):
    new = accepted(a.new, a.new_rescore) if not a.all_new else [json.load(open(f)) for f in sorted(glob.glob(str(Path(a.new) / "calls/*.json")))]
    old = accepted(a.old, a.old_rescore)
    used = set(); pairs = []
    if a.pair_by_plan:                              # colloquial A/B: the same plan in both arms (new = guidance ON, old = guidance OFF)
        oldp = {o["plan"]["plan_id"]: o for o in ([json.load(open(f)) for f in sorted(glob.glob(str(Path(a.old) / "calls/*.json")))])}
        pairs = [(n, oldp[n["plan"]["plan_id"]]) for n in new if n["plan"]["plan_id"] in oldp]; new = []
    for n in new:
        cand = [o for o in old if o["plan"]["plan_id"] not in used and o["plan"]["language"] == n["plan"]["language"]]
        cand.sort(key=lambda o: (o["plan"]["direction"] != n["plan"]["direction"], o["plan"]["plan_id"]))
        if cand: used.add(cand[0]["plan"]["plan_id"]); pairs.append((n, cand[0]))
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    clients = {j: make_client(j, ledger_path=out / "api_ledger.jsonl", cache=False) for j in JUDGES}
    rows = []

    async def judge(cl, A, B, ref):
        msg = f"CALL A\n{transcript(A)}\n\nCALL B\n{transcript(B)}"
        r = await cl.complete(LLMRequest(system=SYS, messages=[Message(role="user", content=msg)], stage="blind_preference", max_tokens=4000,
                                         metadata={"ref": ref}))
        t = r.text or ""; i = t.find("{"); return json.JSONDecoder().raw_decode(t[i:])[0]
    for n, o in pairs:                              # judge-stability/1: each judge twice, the second time in swapped order
        flip = int(hashlib.sha256((n["plan"]["plan_id"] + o["plan"]["plan_id"]).encode()).hexdigest(), 16) % 2 == 1
        per = {}
        for jn, cl in clients.items():
            verdicts = []
            for k, fl in enumerate((flip, not flip)):
                A, B = (o, n) if fl else (n, o)
                try:
                    v = await judge(cl, A, B, f"pref-{n['plan']['plan_id']}-{jn}-{k + 1}")
                    w = v.get("winner"); verdicts.append(("tie" if w == "tie" else ("new" if (w == "A") != fl else "old"), v.get("reason")))
                except Exception as e:  # noqa: BLE001
                    verdicts.append(("error", str(e)[:120]))
            (w1, r1), (w2, r2) = verdicts
            per[jn] = {"verdict_1": w1, "verdict_2": w2, "stable": w1 == w2 and w1 != "error", "winner": w1 if (w1 == w2 and w1 != "error") else "unstable", "reason": r1}
        ws = {x["winner"] for x in per.values()}
        stable = all(x["stable"] for x in per.values()) and len(ws) == 1      # all judges stable AND agreeing
        first = next(iter(per.values()))
        rows.append({"new": n["plan"]["plan_id"], "old": o["plan"]["plan_id"], "judges": per, "verdict_1": first["verdict_1"], "verdict_2": first["verdict_2"],
                     "stable": stable, "winner": ws.pop() if stable else "unstable", "reason": first["reason"]})
    s = {k: sum(1 for r in rows if r["winner"] == k) for k in ("new", "old", "tie", "unstable")}
    s["agreement_rate"] = round(sum(r["stable"] for r in rows) / max(len(rows), 1), 3)
    s["preference_new_among_stable"] = round(s["new"] / max(s["new"] + s["old"] + s["tie"], 1), 3)
    (out / "rows.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    (out / "SUMMARY.json").write_text(json.dumps({"judges": JUDGES, "pairs": len(rows), **s}, indent=1))
    print(json.dumps({"judges": JUDGES, "pairs": len(rows), **s}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("new"); ap.add_argument("old"); ap.add_argument("out"); ap.add_argument("--old-rescore"); ap.add_argument("--new-rescore", help="GOLD-T1b FINAL: {plan: {after: [...]}} for the new run"); ap.add_argument("--all-new", action="store_true", help="every generated new call, not only accepted"); ap.add_argument("--pair-by-plan", action="store_true", help="pair the same plan id across two runs (A/B)")
    asyncio.run(main(ap.parse_args()))
