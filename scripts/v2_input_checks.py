"""v2 input checks (docs/CALL_SPEC.md section 4). Free: ZEN_NO_SPEND=1, no provider call. Prints PASS/FAIL per check with the rule
IDs it enforces. Exit code 1 if any check fails (a batch must not start).
Usage: v2_input_checks.py [--calls 40] [--seed S] [--prompts 10] [--out FILE.json]"""
import os
os.environ["ZEN_NO_SPEND"] = "1"
import argparse
import asyncio
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.argv_saved = list(sys.argv); sys.argv = [sys.argv[0], "--profile", "zen-v2-single"]
sys.path.insert(0, str(REPO / "scripts")); sys.path.insert(0, str(REPO / "src"))
import v2_run as R  # noqa: E402  (sets the zen-v2-single profile env)
sys.argv = sys.argv_saved

import yaml  # noqa: E402

SIT = REPO / "registries/domains/automotive/situations"
RESULTS: list[dict] = []


def check(cid: str, rules: str, ok: bool, detail: str, n=None):
    RESULTS.append({"check": cid, "rules": rules, "pass": bool(ok), "detail": detail, **({"n": n} if n is not None else {})})


def c1_situations():
    import neutralise_situations as N
    import slot_names as S
    from zen.simulation.author_mode import remap_ids, vary_records
    from zen.simulation.situation import build, load
    from zen.simulation.world_check import issues
    files = sorted(SIT.glob("*.yaml")); lang, names, circ, world = [], [], [], []
    for f in files:
        d = yaml.safe_load(f.read_text())
        if list(N.flagged(d)): lang.append(f.name)
        if S.NAME_RX.findall(json.dumps({k: v for k, v in d.items() if k != "name_slots"}, ensure_ascii=False)): names.append(f.name)
        if N.circ_flagged_file(d): circ.append(f.name)
        try:
            s = load(f); w = build(s); remap_ids(w, s); vary_records(w, s, s.language)
            if issues(w.initial_state): world.append(f.name)
        except Exception as e:  # noqa: BLE001
            world.append(f"{f.name}: {type(e).__name__}")
    check("4.1a no Indic / romanised-Hindi prose / language names", "L1", not lang, f"{len(lang)} of {len(files)} situations flagged {lang[:3]}")
    check("4.1b no literal person names (slots only)", "L4", not names, f"{len(names)} of {len(files)} situations name a person {names[:3]}")
    check("4.1c no caller circumstance in a situation", "L4 / section 3", not circ, f"{len(circ)} flagged {circ[:3]} (core-fact allowlist applied)")
    check("4.1d every situation builds a consistent world", "W1", not world, f"{len(world)} of {len(files)} fail {world[:3]}")


def c2_profiles():
    from zen.engine import planted_lines as PL
    from zen.engine.v2_gates import PROMISE, translit_words
    from zen.simulation import author_mode as AM
    from zen.simulation.name_slots import FIRST_NAMES, _pool
    from zen.simulation.stt_channel import channel
    TIME = re.compile(r"\d|बजे|मिनट|घंटे|कल|परसों|மணி|நிமிஷ|நாளைக்கு|tomorrow|minute", re.I)
    bad = []
    for lang in ("hi-IN", "ta-IN"):
        ex = list(AM.EXAMPLE_TURNS[lang]) + [AM.SCRIPT_EX[lang], AM.NO_TIME[lang][1]] + list(PL.BARGE[lang])
        for x in ex:
            if translit_words(x, lang): bad.append(f"{lang} script: {x[:30]}")
            if any(rx.search(x) for rx in PROMISE.values()): bad.append(f"{lang} promise: {x[:30]}")
            if x not in PL.BARGE[lang] and TIME.search(x): bad.append(f"{lang} time: {x[:30]}")
            if x in PL.BARGE[lang] and re.search(r"\d", channel(x, lang, [])[0]): bad.append(f"{lang} barge number: {x[:30]}")
    check("4.2a profile examples and barge lines pass the script, promise and time checks", "L2, A1, G1", not bad, f"{len(bad)} failures {bad[:3]}")
    hi_first = {f for g in ("male", "female") for f, _ in _pool("hi-IN")[g]}
    ta_first = {f for g in ("male", "female") for f, _ in _pool("ta-IN")[g]}
    mix = sorted(ta_first & hi_first)
    check("4.2b name pools are regional (no name in both pools)", "L4", not mix, f"overlap {mix}")
    rto = {l: {r[:2] for _, _, r in AM.CITIES[l]} for l in AM.CITIES}
    check("4.2c dealer cities carry their own RTO (ta: TN; hi: UP/DL)", "L4", rto["ta-IN"] == {"TN"} and rto["hi-IN"] <= {"UP", "DL"}, f"{rto}")
    ta_addr = AM.ADDRESS["male"]["ta-IN"] + AM.ADDRESS["female"]["ta-IN"]
    check("4.2d honorifics fit the language (no 'ji' in ta-IN)", "L3", not re.search(r"\bji\b|जी", ta_addr), f"ta-IN forms: {ta_addr}")
    an = {l: len(v) for l, v in AM.AGENTS.items()}
    check("4.2e agent names >= 6 per language, both genders", "section 3 persona", all(v >= 6 for v in an.values()) and all({g for _, g in v} == {"male", "female"} for v in AM.AGENTS.values()), f"{an}")


def c3_plan(n, seed):
    from zen.engine.exposure import build as xbuild
    from zen.engine.planner import plan_v2
    ps = plan_v2({"items": {}}, {}, n, seed, exclude=["AUT-ARCH-SALES-EMI"])
    lang = collections.Counter(p["language"] for p in ps); arch = collections.Counter(p["archetype"] for p in ps)
    nat = sum(p["mode"] == "naturalistic" for p in ps) / len(ps)
    circ = collections.Counter(p["circumstance"]["id"] for p in ps)
    first = collections.Counter(((p.get("persona") or {}).get("name") or "").split(" ")[0] for p in ps if p.get("persona"))
    execs = set(xbuild()["archetypes"]) - {"AUT-ARCH-SALES-EMI"}
    check("4.3a language each >= 45%", "section 3", all(lang[l] / len(ps) >= 0.45 for l in ("hi-IN", "ta-IN")), f"{dict(lang)}")
    low = sorted(a for a in execs if arch.get(a, 0) < 2); hi = sorted(a for a, c in arch.items() if c / len(ps) > 0.20)
    check("4.3b every executable archetype >= 2 per 40, none > 20%", "section 3", not low and not hi, f"below 2: {low}; above 20%: {hi}; mix {dict(arch)}")
    check("4.3c naturalistic 25-35%", "section 3", 0.25 <= nat <= 0.35, f"{nat:.0%}")
    caps = {"driving": .10, "competitor_offer": .10, "event_deadline": .10}
    over = {k: v for k, v in circ.items() if k != "none" and (v / len(ps) > caps.get(k, .15))}
    check("4.3d circumstance caps (driving, competitor, event <= 10%; any one <= 15%)", "section 3", not over, f"{dict(circ)}")
    check("4.3e no first name twice in the batch", "section 3 persona", (not first) or max(first.values()) <= 1,
          f"{len(first)} personas drawn" if first else "personas are drawn at run time (v2_run); checked in 4.4")
    return ps


def c4_worlds(ps):
    from zen.engine import planted_lines as PL
    from zen.registries.domain import load_tools
    from zen.simulation.author_mode import precompute, remap_ids, vary_records
    from zen.simulation.persona import draw
    from zen.simulation.situation import build
    from zen.simulation.world_check import issues
    tl = load_tools("automotive"); world_bad, infeasible, ids = [], [], collections.defaultdict(set); models = collections.Counter(); firsts = collections.Counter()
    for lang in ("hi-IN", "ta-IN"):
        pl_ = [p for p in ps if p["language"] == lang]
        for p, per in zip(pl_, draw(f"v2|seed-check|b0", len(pl_), language=lang)): p["persona"] = per
    R.MODEL_COUNT.clear(); R.BATCH_N[0] = len(ps)
    for p in ps:
        firsts[(p["persona"]["name"] or "").split(" ")[0]] += 1
        s = R.feasible_situation(p)
        if s is None: infeasible.append(f"{p['plan_id']}: no situation"); continue
        w = build(s); remap_ids(w, s); vary_records(w, s, s.language)
        if issues(w.initial_state): world_bad.append(p["plan_id"])
        js = json.dumps(w.initial_state, ensure_ascii=False)
        models.update(set(re.findall(r'"model": "([^"]+)"', js)))
        for i in set(re.findall(r"\b[A-Z]{2,4}-\d{3,6}\b", js)): ids[i].add(p["plan_id"])
        pc = precompute(w); tools = set(w.scenario.tools)
        for c in p["conditions"]:
            k = c["condition"]
            if k.startswith("tool_fault:") and k[11:] not in tools: infeasible.append(f"{p['plan_id']}: fault on {k[11:]} not in scenario")
            if k in ("caller_act:gives_key", "caller_act:gives_arguments") and c.get("tool") not in pc: infeasible.append(f"{p['plan_id']}: lookup {c.get('tool')} not due")
            if k == "caller_act:temporal_expression" and not any(any(x in pp for pp in (tl[t].parameters or {}) for x in ("date", "when")) for t in tools if t in tl):
                infeasible.append(f"{p['plan_id']}: no dated tool")
    reused = {i: sorted(v) for i, v in ids.items() if len(v) > 1}
    check("4.4a per-call worlds consistent", "W1", not world_bad, f"{len(world_bad)} of {len(ps)} {world_bad[:3]}")
    check("4.4b record IDs unique across the batch", "W2", not reused, f"{len(reused)} IDs in >1 call {list(reused.items())[:2]}")
    dropped = [(p["plan_id"], p["dropped_infeasible"]) for p in ps if p.get("dropped_infeasible")]
    check("4.4c every planted condition feasible in its world", "P1", not infeasible, f"{len(infeasible)} {infeasible[:3]}; plants dropped before spend: {dropped}")
    top = models.most_common(1)[0] if models else ("-", 0)
    check("4.4d no car model > 45% of calls (Group 1 cap, owner 2026-11-27; P1 deferred)", "section 3", top[1] / len(ps) <= 0.45, f"top {top[0]} {top[1]}/{len(ps)}")
    dup = {k: v for k, v in firsts.items() if v > 1}
    check("4.4e no persona first name twice", "section 3 persona", not dup, f"{dup}" if dup else f"{len(firsts)} distinct")


def c5_prompts(ps, k):
    from zen.engine.planted_lines import lines
    from zen.simulation.author_mode import run_author
    from zen.simulation.name_slots import _pool
    class Cap(Exception): pass
    got = {}
    class Fake:
        p = type("P", (), {"profile": "capture"})()
        def __init__(self, pid): self.pid = pid
        async def complete(self, req):
            got[self.pid] = req.system; raise Cap()
    other_names = {l: {f for g in ("male", "female") for f, _ in _pool(o)[g]} - {f for g in ("male", "female") for f, _ in _pool(l)[g]}
                   for l, o in (("hi-IN", "ta-IN"), ("ta-IN", "hi-IN"))}
    bad_lang, bad_parts, bad_conf, errs = [], [], [], []
    R.MODEL_COUNT.clear()
    for p in ps[:k]:
        s = R.feasible_situation(p)
        try:
            asyncio.run(run_author(s, Fake(p["plan_id"]), [], p))
        except Exception as e:  # noqa: BLE001
            if p["plan_id"] not in got: errs.append(f"{p['plan_id']}: {type(e).__name__}: {str(e)[:80]}")
        sysm = got.get(p["plan_id"])
        if not sysm: continue
        prof = sysm.split("PLANNED CIRCUMSTANCES")[1] if "PLANNED CIRCUMSTANCES" in sysm else sysm
        other_script = r"[஀-௿]" if p["language"] == "hi-IN" else r"[ऀ-ॣ०-ॿ]"
        on = [n for n in other_names[p["language"]] if re.search(rf"\b{n}\b", prof)]
        if re.search(other_script, prof) or on: bad_lang.append(f"{p['plan_id']} {on[:2]}")
        if "THE AGENT'S TOOLS" not in sysm or "WHAT THE LOOKUPS RETURN" not in sysm: bad_parts.append(p["plan_id"])
        for c in p["conditions"]:
            if c["condition"].startswith("stt_confusion:") and "HEARS «" not in sysm: bad_conf.append(p["plan_id"])
    check("4.5a author prompt holds only the call language's profile", "L1, L4", not bad_lang, f"{len(bad_lang)} of {len(got)} prompts {bad_lang[:3]}")
    check("4.5b tool schemas and precomputed results whole (no truncation)", "A2, G1", not bad_parts and not errs, f"missing parts {bad_parts[:3]}; build errors {errs[:2]}")
    check("4.5c planted confusions shown in their recognised form", "G2", not bad_conf, f"{len(bad_conf)} prompts without the heard form")


def c6_spend():
    p = subprocess.run([sys.executable, str(REPO / "scripts/v2_run.py"), "/tmp/zen_input_check_refusal", "--calls", "1", "--profile", "zen-v2-single"],
                       capture_output=True, text=True, timeout=120, env={**os.environ, "ZEN_NO_SPEND": ""})
    refused = p.returncode != 0 and "--run-id and --budget-usd" in (p.stdout + p.stderr)
    src = (REPO / "scripts/v2_rescore.py").read_text()
    ns = src.index('os.environ["ZEN_NO_SPEND"] = "1"') < src.index("import v2_run")
    check("4.6 spend guard (run id + cap required; rescore no-spend)", "section 4.6", refused and ns, f"real run refused: {refused}; rescore no-spend: {ns}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--calls", type=int, default=40); ap.add_argument("--seed", type=int, default=1001)
    ap.add_argument("--prompts", type=int, default=10); ap.add_argument("--out", default=None); a = ap.parse_args()
    c1_situations(); c2_profiles(); ps = c3_plan(a.calls, a.seed); c4_worlds(ps); c5_prompts(ps, a.prompts); c6_spend()
    for r in RESULTS: print(("PASS " if r["pass"] else "FAIL ") + f"{r['check']} [{r['rules']}] — {r['detail']}")
    print(f"{sum(r['pass'] for r in RESULTS)}/{len(RESULTS)} checks pass")
    if a.out: Path(a.out).write_text(json.dumps(RESULTS, ensure_ascii=False, indent=1))
    sys.exit(0 if all(r["pass"] for r in RESULTS) else 1)
