"""Blind real-vs-simulated discrimination test (realism-discrimination/1, 2026-11-22).

Each item pairs an 8-turn window from a REAL automotive production call (private, PII-scrubbed) with an 8-turn window from
a SIMULATED call, in the SAME representation (customer = STT-recognised text, agent = delivered speech). Order is random.
Two judges (Sonnet, Gemini) say which window is the real call and why. Accuracy near 50% means the simulation cannot be told
apart from real calls; accuracy near 100% means it is clearly synthetic. The reasons are coded into categories to identify
WHAT gives the simulation away (length, formality, information bundling, politeness, agent verbosity, ...).
Raw real text never leaves the private folder except to the org's own model proxy (as for annotation); outputs in the repo
or report are aggregates only.
Usage: python scripts/realism_discrimination.py <out_dir> <label>=<glob of sim records> [...] [--pairs 24]"""
import asyncio, glob, json, random, re, sys
from pathlib import Path

from zen.generation.generator import extract_json
from zen.providers.base import LLMRequest, make_client
from zen.schemas.checkpoint import Message

sys.path.insert(0, str(Path(__file__).parent))
args = [a for a in sys.argv[2:] if "=" in a and not a.startswith("--")]
NP = int(sys.argv[sys.argv.index("--pairs") + 1]) if "--pairs" in sys.argv else 24
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
_PII = [(re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"), "<email>"), (re.compile(r"(?:\+?91[\s-]?)?\b\d[\d\s-]{8,}\d\b"), "<number>"),
        (re.compile(r"\b[A-Z]{2}\s?\d{1,2}\s?[A-Z]{1,3}\s?\d{3,4}\b"), "<vehicle-no>"), (re.compile(r"\d{6,}"), "<number>")]
CATS = ["turn_length", "information_bundling", "formality_or_bookish", "politeness_or_scripted", "agent_verbosity",
        "too_coherent_or_smooth", "no_recognition_noise", "content_too_specific", "repetition", "other"]
PROMPT = """Two excerpts of Indian phone calls between a business's voice agent and a customer (customer text is speech
recognition output, so it may be noisy or romanised). Exactly ONE excerpt is from a real call; the other was simulated.
Customer names, numbers and brands may be masked in either.

EXCERPT 1:
{a}

EXCERPT 2:
{b}

Which excerpt is the REAL call? Output ONLY JSON: {{"real": 1 | 2, "confidence": 0.5-1.0, "giveaways": [<from {cats}>],
"why": "<one sentence>"}}"""


def scrub(t):
    for rx, rep in _PII:
        t = rx.sub(rep, t or "")
    return t


def window(lines, rng, n=8):
    if len(lines) <= n:
        return lines
    i = rng.randrange(1, len(lines) - n + 1)
    return lines[i:i + n]


def real_windows(rng):
    if "--real-good" in sys.argv:       # good-call reference (2026-11-22): quality-gated + graded, across domains and languages
        gs = [json.loads(l) for l in (Path.home() / "zen_private_prod/good_calls/good_calls.jsonl").read_text().splitlines() if l.strip()]
        return [window([(r, scrub(x)) for r, x in c["turns"]], rng) for c in gs
                if sum(r == "customer" for r, _ in c["turns"]) >= 5 and c.get("language") in ("hi_or_mr", None)
                and ("--real-auto" not in sys.argv or c.get("source") == "auto")]
    calls = [json.loads(l) for l in (Path.home() / "zen_private_prod/auto_sample.jsonl").read_text().splitlines() if l.strip()]
    ws = []
    for c in calls:
        sp = [("agent" if m["role"] == "assistant" else "customer", scrub(m["content"].strip())) for m in c.get("chat_history") or []
              if isinstance(m, dict) and m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str) and m["content"].strip()]
        if sum(r == "customer" for r, _ in sp) >= 5:
            ws.append(window(sp, rng))
    return ws


def _norm(t):
    """Representation match: the same transcript convention on both sides (no punctuation; digits as <n>)."""
    return re.sub(r"\s+", " ", re.sub(r"\d[\d,]*", "<n>", re.sub(r"[?.,!।;:\"“”«»]+", " ", t))).strip()


def sim_windows(pattern, rng):
    ws = []
    for f in sorted(glob.glob(pattern)):
        r = json.loads(Path(f).read_text())
        sp = []
        for e in (r.get("trace") or {}).get("events") or []:
            if e["type"] == "stt_final" and e.get("text"):
                sp.append(("customer", e["text"]))
            elif e["type"] == "agent_generated":
                d = (e.get("delivered_text") if e.get("delivered_text") is not None else e.get("raw_text") or "").replace("<end_call/>", "").strip()
                if d:
                    sp.append(("agent", d))
        if len(sp) >= 6:
            for k in range(3):
                ws.append(window(sp, rng))
    return ws


def fmt(w):
    return "\n".join(f"{r}: {_norm(t) if r == 'customer' else t}" for r, t in w)


async def main():
    rng = random.Random(20261122)
    real = real_windows(rng); rng.shuffle(real)
    judges = {"sonnet": make_client("litellm-sonnet", ledger_path=out / "api_ledger.jsonl", cache=False),
              "gemini": make_client("litellm-gemini-3.7-flash", ledger_path=out / "api_ledger.jsonl", cache=False)}
    summary = {}
    for spec in args:
        label, pat = spec.split("=", 1)
        sims = sim_windows(pat, rng); rng.shuffle(sims)
        n = min(NP, len(sims), len(real))
        rows = []
        for i in range(n):
            real_first = rng.random() < 0.5
            a, b = (real[i], sims[i]) if real_first else (sims[i], real[i])
            for jn, cl in judges.items():
                r = await cl.complete(LLMRequest(system="Output only JSON.", stage="realism_discrimination", max_tokens=3000,
                                                 messages=[Message(role="user", content=PROMPT.format(a=fmt(a), b=fmt(b), cats=CATS))],
                                                 metadata={"ref": f"{label}-{i}-{jn}"}))
                try:
                    d = extract_json(r.text)
                except ValueError:
                    d = {}
                correct = d.get("real") == (1 if real_first else 2)
                rows.append({"label": label, "i": i, "judge": jn, "correct": correct, "confidence": d.get("confidence"),
                             "giveaways": d.get("giveaways") or [], "served": r.model})
        (out / f"{label}.jsonl").write_text("\n".join(json.dumps(x) for x in rows))
        s = {}
        for jn in judges:
            rs = [x for x in rows if x["judge"] == jn]
            g = {}
            for x in rs:
                if x["correct"]:
                    for c in x["giveaways"]:
                        g[c] = g.get(c, 0) + 1
            s[jn] = {"n": len(rs), "accuracy": round(sum(x["correct"] for x in rs) / len(rs), 3) if rs else None,
                     "top_giveaways": sorted(g.items(), key=lambda kv: -kv[1])[:5]}
        summary[label] = s
        print(label, json.dumps(s), flush=True)
    (out / "SUMMARY.json").write_text(json.dumps(summary, indent=1))

asyncio.run(main())
