"""diagnose/1 (owner self-improvement step 1, 2026-11-28): runs after every batch and writes DIAGNOSIS_REPORT.md in the run folder.
Detectors (code, free unless stated):
  1. repeated 3-5-grams that appear in more than 25% of calls (parroted phrases, formula openings);
  2. unplanned STT changes: what the caller SAID vs what the agent HEARD, outside the planted confusions (e.g. saath -> 60);
  3. plants realised in under 30% of the calls that planned them, by use case and plant (dead plants);
  4. calls that end without a closing agent turn (truncation) and the batch stutter rate (target < 20% of calls);
  5. a summary of the blind-check reasons;
  6. gate false-positive check (paid, cross-family, <= $0.10 per batch): a model outside the author's family labels each rejection
     reason, as stored at generation time, as a real defect or a false positive.
No fixes are proposed or applied here (owner: not now). Usage: python -m zen.qa.diagnose <run_dir> [--fp-model <profile>] [--fp-cap 0.10]"""
from __future__ import annotations

import argparse
import asyncio
import collections
import json
import os
import re
from pathlib import Path

VERSION = "diagnose/1"
NGRAM_SHARE = 0.25
PLANT_MIN = 0.30
MARK = r"(?:nahi nahi|नहीं नहीं|nahi|नहीं|illa illa|இல்ல இல்ல|illa|இல்ல|no no|sorry|matlab|मतलब|athaavathu|அதாவது|arre nahi|अरे नहीं)"
STUTTER = re.compile(r"(?:\d|\.\.\.)\s*,?\s*" + MARK + r"\s*,?\s*(?:\d|[^\s.,!?]{2,})|"      # a value, a correction marker, a new value
                     r"\b(\w{2,5})-\s+\1\w*", re.I)                                                # a cut-off word restarted ("boo- booking")
NUM_WORD = re.compile(r"[A-Za-zऀ-ॿ஀-௿]+")


def _calls(run: Path) -> list[dict]:
    return [json.loads(f.read_text()) for f in sorted((run / "calls").glob("*.json"))]


def _turn_texts(d: dict) -> list[tuple[str, str]]:
    out = []
    for t in d["side"].get("final_turns") or []:
        if t.get("speaker") == "agent": out.append(("agent", re.sub(r"<end_call\s*/>", "", t.get("text") or "")))
        elif t.get("speaker") == "customer": out.append(("customer", t.get("said") or ""))
    return out


def ngrams(calls: list[dict]) -> list[dict]:
    seen = collections.defaultdict(set)
    for d in calls:
        for sp, txt in _turn_texts(d):
            w = [x for x in re.split(r"[\s.,!?।;:()\"'«»\-]+", txt.lower()) if x]   # whitespace tokens (Indic matras stay in their word)
            for n in (3, 4, 5):
                for i in range(len(w) - n + 1):
                    seen[(sp, " ".join(w[i:i + n]))].add(d["plan"]["plan_id"])
    N = max(len(calls), 1); rows = [{"speaker": sp, "ngram": g, "calls": len(v), "share": round(len(v) / N, 2)} for (sp, g), v in seen.items()
                                    if len(v) / N > NGRAM_SHARE and len(v) >= 2]
    rows.sort(key=lambda r: (-r["share"], -len(r["ngram"])))
    keep = []
    for r in rows:                                                       # drop n-grams contained in a longer reported one
        if not any(r["ngram"] in k["ngram"] and r["ngram"] != k["ngram"] and k["calls"] >= r["calls"] for k in keep): keep.append(r)
    return keep[:25]


def stt_changes(calls: list[dict]) -> list[dict]:
    from zen.simulation.romanise import romanise
    out = []
    for d in calls:
        ev = d["trace"]["events"]; by = {e["id"]: e for e in ev}
        planned = {c.get("customer_turn") for c in d["side"].get("planted_applied") or []}; ct = 0
        for e in ev:
            if e["type"] == "customer_speech": ct += 1
            if e["type"] != "stt_final" or not e.get("source_event_id"): continue
            src = by.get(e["source_event_id"]) or {}; said = romanise(src.get("reference_text") or src.get("text") or "", d["plan"]["language"])
            heard = e.get("text") or ""
            sw = [w.lower() for w in NUM_WORD.findall(said)]; hw = set(w.lower() for w in NUM_WORD.findall(heard))
            from zen.simulation.stt_channel import NUM_HOMOGRAPHS, _is_num_word
            lost = [w for w in sw if w not in hw]
            bad = [w for w in lost if w in NUM_HOMOGRAPHS or w in ("do", "ek", "sat") or not _is_num_word(w)]   # a non-number word read as a number
            new_digits = [x for x in re.findall(r"\d+", heard) if x not in re.findall(r"\d+", said)]
            lost = bad
            if new_digits and lost and ct not in planned:
                out.append({"call": d["plan"]["plan_id"], "event": e["id"], "lost_words": lost[:4], "new_digits": new_digits[:4]})
    return out


def plants(run: Path, calls: list[dict]) -> list[dict]:
    plans = {p["plan_id"]: p for p in json.loads((run / "plans.json").read_text())} if (run / "plans.json").exists() else {}
    tot, ok = collections.Counter(), collections.Counter()
    for d in calls:
        p = plans.get(d["plan"]["plan_id"]) or d["plan"]; uc = (p.get("frame_unit") or {}).get("use_case") or p.get("archetype")
        dropped = set(d["plan"].get("dropped_unrealised") or []) | set(d["plan"].get("dropped_infeasible") or []) | \
                  {x.get("condition") for x in d["side"].get("dropped_unfit") or []}
        for c in p.get("conditions") or []:
            k = (uc, c["condition"]); tot[k] += 1
            if c["condition"] not in dropped: ok[k] += 1
    return sorted(({"use_case": k[0], "plant": k[1], "planned": n, "realised": ok[k], "rate": round(ok[k] / n, 2)}
                   for k, n in tot.items() if ok[k] / n < PLANT_MIN), key=lambda r: (r["rate"], r["plant"]))


def endings_and_stutter(calls: list[dict]) -> dict:
    from zen.engine.tool_integrity import completeness_issues
    from zen.engine import call_ending as CE                                   # amendment 14: completeness/3 + call-ending/1
    trunc = [d["plan"]["plan_id"] for d in calls if completeness_issues(d["trace"]["events"], d["plan"], ended_by=CE.ended_by(d["trace"]))
             or CE.ending_issues(d["trace"], d.get("side"), d["plan"].get("archetype"))]
    st = [d["plan"]["plan_id"] for d in calls if any(STUTTER.search(t) for sp, t in _turn_texts(d) if sp == "customer")]
    return {"truncated": trunc, "stutter_calls": st, "stutter_rate": round(len(st) / max(len(calls), 1), 2), "stutter_target": "< 0.20"}


def blind(run: Path) -> list[dict]:
    f = run / "blind/rows.json"
    return json.loads(f.read_text()) if f.exists() else []


FP_SYS = ("You check automatic quality gates on synthetic phone calls between an Indian car dealer's voice agent and a customer "
          "(Hindi or Tamil, code-mixed). For EACH listed gate rejection decide whether the call really has that defect "
          "(real_defect) or the gate misread the call (false_positive): e.g. a negated promise counted as a promise, a time the caller "
          "did say counted as ungrounded, the wrong bill line picked, a unit word counted as a claim. Return ONLY JSON: "
          "{\"labels\": [{\"i\": <index>, \"verdict\": \"real_defect\" | \"false_positive\", \"why\": \"<under 20 words>\"}]}")


async def fp_check(calls: list[dict], out: Path, model: str, cap: float) -> list[dict]:
    from zen.engine.audit_gate import mark_tool_outcomes, transcript
    from zen.providers.base import LLMRequest, Message, make_client
    os.environ.update({"ZEN_SPEND_CAP_USD": str(cap), "ZEN_BUDGET_LEDGER_DIRS": str(out), "ZEN_REASONING_BUDGET": "1"})
    cl = make_client(model, ledger_path=out / "api_ledger.jsonl", cache=False); rows = []
    for d in calls:
        reasons = [(g, str(r)) for g, rs in (d.get("gates") or {}).items() for r in rs][:8]
        if not reasons: continue
        msg = ("GATE REJECTIONS:\n" + "\n".join(f"[{i}] {g}: {r[:300]}" for i, (g, r) in enumerate(reasons)) + "\n\nVALIDATOR DETAIL: " +
               "; ".join(f"{x.get('code')}: {x.get('message', '')[:160]}" for x in (d.get("validation") or {}).get("issues") or [])[:1500] +
               "\n\nTRANSCRIPT\n" + transcript(mark_tool_outcomes(d["side"].get("final_turns") or [], d["trace"]["events"])))
        try:
            r = await cl.complete(LLMRequest(system=FP_SYS, messages=[Message(role="user", content=msg)], stage="gate_fp_check", max_tokens=3000,
                                             metadata={"ref": f"fp-{d['plan']['plan_id']}"}))
            t = r.text or ""; v = json.JSONDecoder().raw_decode(t[t.find("{"):])[0]
            for x in v.get("labels") or []:
                i = x.get("i")
                if isinstance(i, int) and i < len(reasons):
                    rows.append({"call": d["plan"]["plan_id"], "gate": reasons[i][0], "reason": reasons[i][1][:160], "verdict": x.get("verdict"), "why": x.get("why")})
        except Exception as e:  # noqa: BLE001
            rows.append({"call": d["plan"]["plan_id"], "gate": "?", "reason": "", "verdict": "error", "why": str(e)[:120]})
    return rows


def _run_async(coro):
    """asyncio.run, also from inside a running event loop (v2_run's async main calls report): runs on a worker thread."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    import concurrent.futures
    with concurrent.futures.ThreadPoolExecutor(1) as ex:
        return ex.submit(asyncio.run, coro).result()


def report(run: Path, fp_model: str | None = None, fp_cap: float = 0.10) -> Path:
    calls = _calls(run); out = run / "diagnosis"; out.mkdir(exist_ok=True)
    ng, stt, pl, es, bl = ngrams(calls), stt_changes(calls), plants(run, calls), endings_and_stutter(calls), blind(run)
    fp = _run_async(fp_check(calls, out, fp_model, fp_cap)) if fp_model else []
    spend = sum((json.loads(l).get("cost_usd") or 0) for l in (out / "api_ledger.jsonl").read_text().splitlines() if l.strip()) if (out / "api_ledger.jsonl").exists() else 0.0
    L = [f"# Diagnosis report — {run.name}", "", f"{VERSION} · {len(calls)} calls · false-positive check: {fp_model or 'not run'} (spend ${spend:.4f}, cap ${fp_cap})", "",
         "## 1. Repeated phrases (3-5-grams in > 25% of calls)", "", "| Speaker | Phrase | Calls | Share |", "|---|---|---|---|"]
    L += [f"| {r['speaker']} | {r['ngram']} | {r['calls']} | {r['share']} |" for r in ng] or ["| — | none | | |"]
    L += ["", "## 2. Unplanned STT changes (said vs heard, outside planted confusions)", ""]
    L += [f"- {r['call']} {r['event']}: words {r['lost_words']} became digits {r['new_digits']}" for r in stt] or ["- none"]
    L += ["", "## 3. Plants realised in < 30% of the calls that planned them", "", "| Use case | Plant | Planned | Realised | Rate |", "|---|---|---|---|---|"]
    L += [f"| {r['use_case']} | {r['plant']} | {r['planned']} | {r['realised']} | {r['rate']} |" for r in pl] or ["| — | none | | | |"]
    L += ["", "## 4. Endings and stutter", "", f"- Calls without a closing agent turn: {len(es['truncated'])} {es['truncated']}",
          f"- Stutter rate: {es['stutter_rate']} ({len(es['stutter_calls'])} of {len(calls)} calls; target {es['stutter_target']}) {es['stutter_calls']}"]
    L += ["", "## 5. Blind-check reasons", ""]
    L += [f"- {r['new']} vs {r['old']}: {r['verdict_1']}/{r['verdict_2']} -> {r['winner']}: {r['reason']}" for r in bl] or ["- no blind check in this run"]
    L += ["", "## 6. Gate false-positive check (rejections as stored at generation time)", "", "| Call | Gate | Verdict | Why |", "|---|---|---|---|"]
    L += [f"| {r['call']} | {r['gate']} | {r['verdict']} | {r['why']} |" for r in fp] or ["| — | not run | | |"]
    (out / "diagnosis.json").write_text(json.dumps({"ngrams": ng, "stt": stt, "plants": pl, "endings": es, "fp": fp, "spend_usd": spend}, ensure_ascii=False, indent=1))
    p = run / "DIAGNOSIS_REPORT.md"; p.write_text("\n".join(L) + "\n"); return p


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("run"); ap.add_argument("--fp-model"); ap.add_argument("--fp-cap", type=float, default=0.10)
    a = ap.parse_args(); print(report(Path(os.path.expanduser(a.run)), a.fp_model, a.fp_cap))
