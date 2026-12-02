"""Implementation dossier generator (offline, no model calls, no engine changes). Writes a static, cross-linked, client-side-searchable viewer to docs/review/dossier/.
Counts, IDs and SYNTHETIC text only. Every generated file is checked with scripts/prod_overlap_check.py; files with hits are withheld (replaced by a stub) and counted.
Usage: build_dossier.py [--out docs/review/dossier] [--run-control <jobs dir>] ...  (defaults use the stored synthetic screening runs under ~/zen_experiments)."""
import argparse, ast, hashlib, html, json, os, re, subprocess, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
EXP = Path.home() / "zen_experiments"; MAIN = Path.home() / "zen_dev/Zen_Eval_Data_Engine"
SEARCH: list[dict] = []; SRC_INDEX: dict[str, str] = {}
REDACT = {"bad": None, "count": 0, "windows": 0}; REDACTIONS: dict[str, int] = {}; CUR = {"page": "?"}


def _bad():
    if REDACT["bad"] is None:
        import prod_overlap_check as POC
        cust, agent, *_ = POC.production_grams(Path.home() / "zen_private_prod"); REDACT["bad"] = (cust | agent, POC.W)
    return REDACT["bad"]


def redact(text: str) -> str:
    """mask every word covered by a 6-word window that occurs in production call turns (local check; counts only are kept)."""
    bad, W = _bad(); text = str(text)
    if len(text) < 25: return text
    toks = [(m.start(), m.end(), m.group(0).lower()) for m in W.finditer(text)]; mark = [False] * len(toks); win = 0
    for i in range(len(toks) - 5):
        if " ".join(t[2] for t in toks[i:i + 6]) in bad:
            win += 1
            for j in range(i, i + 6): mark[j] = True
    if not win: return text
    out, last = [], 0
    for (a, b, _), m in zip(toks, mark):
        if m: out += [text[last:a], "[REDACTED]"]; last = b
    out.append(text[last:]); REDACT["count"] += sum(mark); REDACT["windows"] += win; REDACTIONS[CUR["page"]] = REDACTIONS.get(CUR["page"], 0) + win
    return "".join(out)


esc = lambda s: html.escape(redact(s), quote=True)        # noqa: E731


def sh(*a): return subprocess.run(a, cwd=REPO, capture_output=True, text=True).stdout.strip()


COMMIT = sh("git", "rev-parse", "--short=12", "HEAD"); COMMIT_FULL = sh("git", "rev-parse", "HEAD")
try:
    from zen.engine import gate_suite as GS; GATE = GS.version()
except Exception as e:  # noqa: BLE001
    GATE = f"unavailable ({type(e).__name__})"
GENERATED = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
NAV = [("index.html", "Index"), ("1_pipeline.html", "1 Pipeline"), ("2_prompts.html", "2 Prompts"), ("3_gates_metrics.html", "3 Gates and metrics"), ("4_registries.html", "4 Data and registries"),
       ("5_protocol_costs.html", "5 Protocol and costs"), ("6_known_issues.html", "6 Known issues")]
CSS = """:root{--bg:#fff;--fg:#161616;--mut:#666;--line:#8884;--ac:#1a56c4;--card:#f6f6f4;--ok:#1f7a4d;--bad:#b3261e}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#161615;--fg:#eee;--mut:#aaa;--ac:#7aa7ff;--card:#222221;--ok:#4cc38a;--bad:#ff8a80}}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 system-ui,sans-serif}.w{max-width:1180px;margin:0 auto;padding:10px max(16px,env(safe-area-inset-left,0px))}
header.h{background:var(--card);border-bottom:1px solid var(--line);padding:8px 0;position:sticky;top:0;z-index:5}header.h .w{padding-top:0;padding-bottom:0}
nav a{margin-right:12px;white-space:nowrap}a{color:var(--ac)}.mut{color:var(--mut)}h1{font-size:21px}h2{font-size:17px;margin-top:26px;border-bottom:1px solid var(--line);padding-bottom:3px}h3{font-size:14px}
table{border-collapse:collapse;width:100%;font-size:13px}td,th{border-bottom:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}.sc{overflow-x:auto}
pre,code{font:12px/1.45 ui-monospace,SFMono-Regular,monospace}pre{background:var(--card);padding:8px;border-radius:6px;overflow-x:auto;white-space:pre-wrap;word-break:break-word}
details{margin:6px 0}summary{cursor:pointer;font-weight:600}.blk{border-left:3px solid var(--ac);padding-left:8px;margin:6px 0}.src a.ln{color:var(--mut);text-decoration:none;user-select:none;display:inline-block;min-width:44px;text-align:right;margin-right:10px}
.src{white-space:pre;overflow-x:auto}.src span:target{background:#ffd54f55}.chip{border:1px solid var(--line);border-radius:10px;padding:0 7px;font-size:12px}.ok{color:var(--ok)}.bad{color:var(--bad)}
#q{width:260px;max-width:60vw;padding:3px 6px}#res{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:6px;margin-top:6px;display:none;max-height:50vh;overflow:auto}
.dl{display:grid;grid-template-columns:1fr 1fr;gap:8px}.dl pre{margin:0}ins{background:#1f7a4d33;text-decoration:none}del{background:#b3261e33}svg text{font:12px system-ui;fill:var(--fg)}svg rect{fill:var(--card);stroke:var(--ac)}svg a:hover rect{fill:#ffd54f55}"""
JS = """const Q=document.getElementById('q'),R=document.getElementById('res');let IDX=null;
async function load(){if(IDX)return IDX;try{IDX=await (await fetch(BASE+'search.json')).json()}catch(e){IDX=[]}return IDX}
Q&&Q.addEventListener('input',async()=>{const t=Q.value.trim().toLowerCase();if(t.length<2){R.style.display='none';return}const ix=await load();const w=t.split(/\\s+/);
 const hits=ix.filter(e=>w.every(x=>(e.t+' '+e.x).toLowerCase().includes(x))).slice(0,40);R.innerHTML=hits.length?hits.map(e=>'<div><a href="'+BASE+e.u+'">'+e.t.replace(/</g,'&lt;')+'</a> <span class=mut>'+e.x.slice(0,110).replace(/</g,'&lt;')+'</span></div>').join(''):'<span class=mut>no match</span>';R.style.display='block'});"""


def shell(title, body, depth=0):
    base = "../" * depth
    nav = "".join(f'<a href="{base}{u}">{esc(t)}</a>' for u, t in NAV)
    return (f'<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>{esc(title)} · dossier</title><style>{CSS}</style>'
            f'<header class=h><div class=w><nav>{nav}<input id=q placeholder="search the dossier" autocomplete=off></nav>'
            f'<div class=mut>commit <b>{COMMIT}</b> · gate-suite <b>{esc(GATE)}</b> · generated {GENERATED} · read-only · counts, IDs and synthetic text only</div><div id=res></div></div></header>'
            f'<div class=w>{body}</div><script>const BASE="{base}";{JS}</script>')


def add_search(url, title, text): SEARCH.append({"u": url, "t": title, "x": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text))[:600]})


def src_url(path, line=None, depth=0): return "../" * depth + f"src/{path}.html" + (f"#L{line}" if line else "")


SRC_SET: set = set()


def ref(path, line=None, depth=0, label=None):
    p = str(path)
    if SRC_SET and p not in SRC_SET: return f"<code>{esc(label or (p + (':' + str(line) if line else '')))}</code>"       # no rendered source view for this path
    return f'<a href="{src_url(p, line, depth)}"><code>{esc(label or (p + (":" + str(line) if line else "")))}</code></a>'


def loc(path, pattern, nth=1):
    f = REPO / path
    if not f.exists(): return None
    n = 0
    for i, l in enumerate(f.read_text(errors="ignore").splitlines(), 1):
        if re.search(pattern, l):
            n += 1
            if n == nth: return i
    return None


def write(rel, content):
    f = OUT / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(content)


def table(rows, head, raw=False):
    t = "<div class=sc><table><tr>" + "".join(f"<th>{esc(h)}</th>" for h in head) + "</tr>"
    for r in rows: t += "<tr>" + "".join(f"<td>{c if raw else esc(c)}</td>" for c in r) + "</tr>"
    return t + "</table></div>"


# ------------------------------------------------------------------------------------------------------------- source views
SRC_EXCLUDE = re.compile(r"(colloquial_(register|sanitized)|mined_patterns|production_labels|\.zen/|/datasets/|/dispatch/|\.jsonl$|\.xlsx$|\.zip$|\.tgz$|fixtures/integrity|zenvoice_bench)")


def source_files() -> list[str]:
    out = []
    for f in sh("git", "ls-files").splitlines():
        if SRC_EXCLUDE.search(f): continue
        if f.startswith(("src/", "scripts/", "prompts/", "configs/", "docs/amendments/", "docs/lessons/", "docs/review/", "registries/evaluation/", "registries/engine_profiles", "registries/linguistic/skill", "registries/linguistic/stopwords", "registries/linguistic/script", "registries/linguistic/stt_", "registries/linguistic/l2_", "registries/linguistic/english_domain", "registries/domains/automotive/", "registries/linguistic/production_aggregates/", "registries/linguistic/agent_turn", "tests/unit/", "tests/gate_kats/test_")) or f in ("CLAUDE.md", "README.md", "docs/FINAL_PLAN.md", "docs/V3_BACKLOG.md", "docs/STATUS_2026-12-02.md", "docs/M_META.md", "docs/GOLD_T5.md"):
            p = REPO / f
            if p.is_file() and not p.is_symlink() and p.stat().st_size < 400_000 and f.endswith((".py", ".yaml", ".yml", ".json", ".md", ".txt", ".j2", ".sh")) and not f.startswith("docs/review/"): out.append(f)
    return sorted(out)


def build_sources(files):
    for f in files:
        CUR["page"] = f"src/{f}.html"; txt = redact((REPO / f).read_text(errors="replace")); lines = txt.splitlines(); depth = f.count("/") + 1
        body = f'<h1>{esc(f)}</h1><div class=mut>{len(lines)} lines · commit {COMMIT} · <a href="{"../" * depth}index.html">dossier index</a></div><div class=src>' + "".join(
            f'<span id="L{i}"><a class=ln href="#L{i}">{i}</a>{esc(l)}\n</span>' for i, l in enumerate(lines, 1)) + "</div>"
        write(f"src/{f}.html", shell(f, body, depth))
        defs = [(i, l.strip()) for i, l in enumerate(lines, 1) if re.match(r"\s*(async def|def|class) \w+", l)] if f.endswith(".py") else []
        add_search(f"src/{f}.html", f, " ".join(f"{n}:{d[:60]}" for n, d in defs[:40]))
        for n, d in defs: SEARCH.append({"u": f"src/{f}.html#L{n}", "t": f"{f}:{n}", "x": d[:140]})


# ------------------------------------------------------------------------------------------------------------- 1 PIPELINE
def pipeline_page():
    L = lambda p, pat, n=1: loc(p, pat, n)   # noqa: E731
    steps = [
        ("plan", "Plan (code, no model)", ("src/zen/engine/planner.py", r"^def plan_v2"), "coverage ledger, outcome ledger, n calls, seed, exclusions; `--no-planned-drops`, plan mix", "plans.json: plan_id, archetype, direction, language, conditions (sub_axis, caller_turn), persona", "none (code)", "none", "planner constraints (plant cap, one disruptive plant in GOLD: `enforce_one_disruptive`), duplicate-world check in the screening harness"),
        ("world", "Situation and world (code)", ("src/zen/engine/v3.py", r"^def prepare_world"), "plan, situation (`simulation/situation.build`)", "world records, id remap, record variation, sandbox initial state", "none (profile `situation: code`)", "none", "caller-view mismatch blocks the call (next step)"),
        ("sync", "Caller-view sync (code)", ("src/zen/engine/caller_sync.py", r"^def |^VERSION"), "world, remap and variation maps", "caller view synced to the sandbox records", "none", "none", "`CallerViewMismatch` (v3.py) in GOLD: the call is blocked before any spend; preflight repeats the check for every plan"),
        ("faults", "Fault plan and planted tool faults (code)", ("src/zen/engine/v3.py", r"fault_plan"), "plan conditions (`tool_fault:*`)", "sandbox fault schedule (a planted fault fires on the tool's first call)", "none", "none", "faults only on eligible steps (planner)"),
        ("prompt", "Agent system prompt assembly", ("src/zen/engine/v3.py", r"agent_system = deployer_v2"), "deployer business prompt + SOP + tool spec lines, colloquial skill guidance, VOICE_STYLE, AGENT_NOTES; profile `zen-v3-gold-b2` additionally applies `agent_prompt_b2.apply`", "`agent_system` (stored in the trace as `agent_system_prompt`); `prompt_blocks` telemetry event", "none (assembly)", "none", "`B2.active()` only for the b2 profile (src/zen/engine/agent_prompt_b2.py)"),
        ("story", "Storyline (LLM) and beats", ("src/zen/engine/storyline.py", r"^async def make|^def make"), "plan, situation", "storyline with beats (kind, line, trigger); `beats()` (v3.py) turns them into the beat queue", "planner = `litellm-sonnet` (Sonnet, thinking low, max_tokens 1500)", "storyline validation fallback to code sampling (`storyline_sampling` decision)", "an invalid storyline is replaced by the seeded sampled one"),
        ("caller", "Caller turn", ("src/zen/engine/v3.py", r"^class Caller"), "caller system prompt (brief, synced view, colloquial slice, cadence, length note), the call so far, current beat", "customer utterance (`Caller.say`)", "`engine-claude-opus` (Opus 5.5, no thinking, max_tokens 1200, openai_compat route, no caching)", "caller drift guard: at most ONE regeneration with a one-line nudge (`caller_guard.py`)", "premature hang-up while a beat is pending, or an unanswered agent question: nudge + one retry; never rejects the call by itself"),
        ("stt", "STT channel (code)", ("src/zen/engine/v3.py", r"^class Channel"), "customer utterance, armed planted confusion, script mode", "recognised text; `planted_applied` only if the corruption was applied (beat-verify/3)", "none", "none", "a confusion beat is realised only when applied; otherwise reported unrealised"),
        ("agent", "Agent turn (tools included)", ("src/zen/engine/v3.py", r"^class RefAgent"), "agent system prompt, recognised caller text, tool schemas, sandbox", "agent line (+ tool calls and sandbox results)", "`vertex-gemini-4-neon` (Gemini 4 Neon, thinking HIGH, max_tokens 12000 in GOLD, native function calling)", "regenerated up to MAX_RETRY (3) times after a per-turn gate failure, with the gate reason as a private note and a rollback of runtime, sandbox and history", "see per-turn gates"),
        ("gates", "Per-turn gates", ("src/zen/engine/v3.py", r"async def gated_agent_turn"), "candidate agent line + events so far", "pass, or failures keyed by gate (promise, authority, unreturned outcome, repeat, address, early close, length soft)", "code; semantic gates flag and 3 Opus votes decide (adjudicate/2)", "MAX_RETRY = 3 regenerations per turn; failures and retries counted apart", "any hard gate failing after retries marks the call failed; a semantic flag cleared by 2-of-3 votes is not a failure"),
        ("tight", "Style tightener (soft)", ("src/zen/engine/v3.py", r"async def tighten"), "a gate-clean agent line over the p90 for its turn function (not a protected question)", "a shorter rewrite, accepted only if numbers, dates, ids and amounts are identical and the hard gates still pass", "`vertex-gemini-4-neon` (thinking LOW, max_tokens 8000)", "none (one attempt)", "rewrite rejected on any changed fact or new hard-gate failure; the original is kept"),
        ("end", "Turn budget and ending", ("src/zen/engine/turn_budget.py", r"^def |^VERSION"), "call length vs the REF-2 p90, goal status", "closing turn and ending (agent closing after the caller's goodbye)", "code", "none", "cap hit without the goal action, or no agent closing: incomplete (call-ending/1)"),
        ("eoc", "End-of-call validation and gates", ("scripts/v2_run.py", r"async def one_v3"), "full trace, side data, sandbox replay", "gate dict `g`: validator, opening, ending, leaks, preconditions, promise, completeness, invariants", "code", "none", "any entry in `g` rejects the call (kept in the ledger; never edited)"),
        ("adj", "End-of-call adjudication", ("src/zen/engine/adjudicator.py", r"^async def adjudicate|^def end_of_call_flags"), "semantic flags with evidence packets", "3 votes: REAL_ERROR or FALSE_POSITIVE; majority decides", "`engine-claude-opus` (Opus, three independent votes; sequential voting is implemented but off)", "none", "a flag kept (majority REAL_ERROR) stays in `g`"),
        ("audit", "Blocking audit", ("src/zen/engine/audit_gate.py", r"^async def audit|^def audit"), "final turns with tool outcomes marked, plan, policies from the prompt", "findings per call, merged into `g['audit']`", "`engine-claude-opus` (family differs from the agent's Google family)", "none", "any audit finding rejects the call"),
        ("verdict", "Verdict, items, realism", ("scripts/v2_run.py", r'"verdict", "gate"'), "g, items", "`verdict` event: spotless_candidate or rejected; designed items to the ledger; realism verdict (code, realism-verdict/1)", "code (no blind judge in the current GOLD pipeline: the pairwise check was dropped after GOLD-T1b)", "none", "realism is reported, not a gate"),
        ("eval", "Equivalence evaluator (offline)", ("scripts/equiv_evaluate.py", r"^def evaluate"), "completed calls of both arms", "EQUIV_STATUS.json, early stop, EQUIV_VERDICT.json", "none", "none", "pre-registered criteria and early stop"),
    ]
    items = []; svg = ['<svg viewBox="0 0 1100 %d" width="100%%" role="img" aria-label="call flow">' % (70 * ((len(steps) + 3) // 4) + 20)]
    for i, (sid, title, (p, pat), inp, out_, model, retry, rej) in enumerate(steps):
        ln = loc(p, pat); x, y = 10 + (i % 4) * 270, 10 + (i // 4) * 70
        svg.append(f'<a href="#{sid}"><rect x="{x}" y="{y}" width="255" height="50" rx="8"/><text x="{x + 10}" y="{y + 20}">{i + 1}. {esc(title[:34])}</text><text x="{x + 10}" y="{y + 38}" opacity=".7">{esc(Path(p).name)}:{ln or "?"}</text></a>')
        items.append(f'<h3 id="{sid}">{i + 1}. {esc(title)}</h3>' + table([["Function", ref(p, ln)], ["Inputs", inp], ["Outputs", out_], ["Model profile and thinking", model], ["Retries", retry], ["What makes it reject", rej]], ["", ""], raw=False).replace(esc(ref(p, ln)), ref(p, ln)))
        add_search("1_pipeline.html#" + sid, f"{i + 1}. {title}", f"{inp} {out_} {model} {retry} {rej}")
    svg.append("</svg>")
    prof = (REPO / "registries/engine_profiles.yaml").read_text()
    envs = {}
    for f in list((REPO / "src").rglob("*.py")) + list((REPO / "scripts").glob("*.py")):
        for i, l in enumerate(f.read_text(errors="ignore").splitlines(), 1):
            for m in re.finditer(r"environ(?:\.get)?\(?\[?\s*[\"'](ZEN_[A-Z0-9_]+)[\"']\]?(?:\s*,\s*([^)]+))?", l):
                envs.setdefault(m.group(1), []).append((str(f.relative_to(REPO)), i, (m.group(2) or "").strip()[:30]))
    erows = [[k, "; ".join(f"{ref(p, ln)} default {esc(d) if d else '–'}" for p, ln, d in v[:3]) + (f" (+{len(v) - 3})" if len(v) > 3 else "")] for k, v in sorted(envs.items())]
    gs = (REPO / "src/zen/engine/gate_suite.py").read_text(); comps = re.findall(r'"((?:src|registries|scripts|prompts|configs)[^"]+)"', gs)
    crows = []
    for c in comps:
        p = REPO / c
        if p.is_file(): crows.append([ref(c), hashlib.sha256(p.read_bytes()).hexdigest()[:16]])
    body = (f'<h1>1. Pipeline map</h1><p>Profiles <b>zen-v3-gold</b> (Control) and <b>zen-v3-gold-b2</b>: identical flow; the only difference is step 5 (agent prompt assembly, {ref("src/zen/engine/agent_prompt_b2.py")}). Click a box to jump to its step.</p>'
            + "".join(svg) + "<h2>Ordered steps</h2>" + "".join(items)
            + f'<h2>Engine profile registry</h2><p>{ref("registries/engine_profiles.yaml")} (read by {ref("src/zen/simulation/opening.py", loc("src/zen/simulation/opening.py", "^def profile"))}; `is_gold()` at {ref("src/zen/simulation/opening.py", loc("src/zen/simulation/opening.py", "^def is_gold"))})</p><pre>{esc(prof)}</pre>'
            + f'<h2>Environment variables still read</h2><p>Every <code>ZEN_*</code> variable read in src and scripts, with file:line and default. `ZEN_V3_GOLD` is a deprecated shim (use the profile).</p>' + table(erows, ["variable", "where read, default"], raw=True)
            + f'<h2>Gate-suite fingerprint</h2><p>{ref("src/zen/engine/gate_suite.py")}; version <b>{esc(GATE)}</b>. Components hashed (sha256, first 16):</p>' + table(crows, ["file", "sha256"], raw=True))
    write("1_pipeline.html", shell("1 Pipeline", body)); add_search("1_pipeline.html", "1 Pipeline map", "call flow plan situation world storyline caller agent gates tightener adjudication audit verdict profiles env gate-suite")


# ------------------------------------------------------------------------------------------------------------- 2 PROMPTS
def blocks_of_agent(system: str):
    from zen.simulation import engine as EN
    from zen.engine import v3 as V3, agent_prompt_b2 as B2
    marks = [("sop_business_prompt + tool_spec_lines", 0, system.find(EN.COACHING_MARKER)), ("voice_style_coaching", system.find(EN.COACHING_MARKER), None), ("agent_notes", system.find("\n\nCALL HANDLING"), None),
             ("agent_rules_1", system.find("\n\nON THE PHONE (agent-rules/1)"), None), ("agent_rules_2", system.find("\nBREVITY (agent-rules/2)"), None), ("ref2_aggregate_line", system.find("\nProduction agents in this language"), None)]
    cuts = sorted({c for _, c, _ in marks if c is not None and c >= 0} | {len(system)}); out = []
    style_end = None
    for i, (name, a, _) in enumerate(marks):
        if a is None or a < 0: continue
        nxt = min([c for c in cuts if c > a] or [len(system)]); out.append((name, a, nxt))
    # split the coaching block into VOICE_STYLE and colloquial guidance
    vs = EN.VOICE_STYLE.replace("REFERENCE-AGENT SPEAKING STYLE", "SPEAKING STYLE"); res = []
    for name, a, b in sorted(out, key=lambda x: x[1]):
        seg = system[a:b]
        if name == "voice_style_coaching":
            j = seg.find("\n\n", len(EN.COACHING_MARKER) + 40 + len(vs) - 80)
            k = seg.find("Keep every fact exactly"); k2 = seg.find("\n\n", k) if k >= 0 else -1
            res += [("voice_style_coaching (COACHING_MARKER + VOICE_STYLE)", seg[:k2 if k2 > 0 else 0]), ("colloquial_skill_guidance (skills + register examples)", seg[k2:] if k2 > 0 else seg)]
        else: res.append((name, seg))
    return res


SRC_OF = {"sop_business_prompt + tool_spec_lines": [("registries/domains/automotive", None), ("src/zen/engine/spec_lines.py", None)], "voice_style_coaching (COACHING_MARKER + VOICE_STYLE)": [("src/zen/simulation/engine.py", r"^VOICE_STYLE")],
          "colloquial_skill_guidance (skills + register examples)": [("src/zen/linguistics/guidance.py", r"^def for_agent")], "agent_notes": [("src/zen/engine/v3.py", r"^AGENT_NOTES")],
          "agent_rules_1": [("src/zen/simulation/engine.py", r"^AGENT_RULES_TEXT")], "agent_rules_2": [("src/zen/simulation/engine.py", r"^AGENT_RULES_2")], "ref2_aggregate_line": [("src/zen/engine/agent_prompt_b2.py", r"^def hi_line")]}


def block_html(name, text, tokens_note, srcs, depth=0):
    links = " · ".join(ref(p, loc(p, pat) if pat else None, depth) if (REPO / p).exists() else esc(p) for p, pat in srcs)
    return f'<details><summary>[BLOCK {esc(name)} · {links} · ≈{round(len(text) * 0.3)} tokens (chars×0.3){esc(tokens_note)}]</summary><pre>{esc(text)}</pre></details>'


def load_requests(job: Path):
    out = []
    f = job / "live/events.jsonl"
    for l in f.read_text(errors="ignore").splitlines() if f.exists() else []:
        if '"request"' in l:
            e = json.loads(l)
            if e["type"] == "request": out.append(e["payload"])
    return out


def prompts_page():
    from zen.simulation import engine as EN
    from zen.engine import agent_prompt_b2 as B2, v3 as V3
    EQ = EXP / "equiv-b2/run/jobs"
    if (EQ / "equiv-control__P2701-001").exists() and (EQ / "equiv-b2__P2701-001").exists():          # the paid equivalence test: REAL requests of both arms (same plans)
        runs = {"hi-IN": EQ / "equiv-control__P2701-001", "ta-IN": EQ / "equiv-control__P2701-000"}; b2runs = {"hi-IN": EQ / "equiv-b2__P2701-001", "ta-IN": EQ / "equiv-b2__P2701-000"}
    else:
        runs = {"hi-IN": EXP / "screen-s1/rerun-1/jobs/baseline__P2602-001", "ta-IN": EXP / "screen-s1/rerun-1/jobs/baseline__P2602-003"}; b2runs = {}
    wave = {"hi-IN": EXP / "screen-s1/wave1/jobs/caller-opus-cached__P2602-001", "ta-IN": EXP / "screen-s1/wave1/jobs/caller-opus-cached__P2602-003"}
    body = ["<h1>2. Every prompt, verbatim, as assembled</h1><p class=mut>Source: SYNTHETIC calls of the paid equivalence test (requests exactly as sent). Control = profile zen-v3-gold, (b2) = zen-v3-gold-b2, same plans. Where the run is available, the (b2) prompt shown is the REAL request and is checked against <code>agent_prompt_b2.apply</code>.</p>"]
    # templates and constants
    consts = [("VOICE_STYLE", "src/zen/simulation/engine.py", r"^VOICE_STYLE", EN.VOICE_STYLE), ("COACHING_MARKER", "src/zen/simulation/engine.py", r"^COACHING_MARKER", EN.COACHING_MARKER), ("AGENT_NOTES", "src/zen/engine/v3.py", r"^AGENT_NOTES", V3.AGENT_NOTES),
              ("AGENT_RULES_TEXT (agent-rules/1)", "src/zen/simulation/engine.py", r"^AGENT_RULES_TEXT", EN.AGENT_RULES_TEXT), ("AGENT_RULES_2 (agent-rules/2)", "src/zen/simulation/engine.py", r"^AGENT_RULES_2", EN.AGENT_RULES_2),
              ("b2 removed clauses", "src/zen/engine/agent_prompt_b2.py", r"^CLAUSES", "\n".join(B2.CLAUSES)), ("b2 REF-2 line (hi-IN)", "src/zen/engine/agent_prompt_b2.py", r"^def hi_line", B2.hi_line()),
              ("CALLER_SYS (caller template)", "src/zen/engine/v3.py", r"^CALLER_SYS", V3.CALLER_SYS)]
    try:
        from zen.simulation import caller_realism as CR; consts += [("caller-realism STYLE paragraph", "src/zen/simulation/caller_realism.py", r"^STYLE", CR.STYLE), ("caller length bands", "src/zen/simulation/caller_realism.py", r"^BANDS", json.dumps(CR.BANDS))]
        for lg in ("hi-IN", "ta-IN"):
            from zen.simulation.author_mode import caller_cadence_line; consts.append((f"caller cadence line ({lg})", "src/zen/simulation/author_mode.py", r"^def caller_cadence_line", caller_cadence_line(lg)))
    except Exception: pass
    body.append("<h2>Source templates and constants</h2>")
    for n, p, pat, txt in consts: body.append(block_html(n, txt, "", [(p, pat)]))
    for lang, job in runs.items():
        rq = load_requests(job)
        if not rq: body.append(f"<p>{lang}: stored run not found</p>"); continue
        body.append(f"<h2>Assembled prompts: {lang} (stored synthetic call {esc(job.name)})</h2>")
        for role, stage in (("agent", "v3_agent"), ("caller", "v3_caller"), ("tightener", "v3_tighten"), ("planner / storyline", "storyline_planner"), ("blind judge / realism", None)):
            rs = [p["request"] for p in rq if p["request"].get("stage") == stage] if stage else []
            if not stage:
                body.append(f"<h3>{role}</h3><p>Not model-based in the current pipeline: the realism verdict is code ({ref('src/zen/evaluation/realism_verdict.py')}); the blind pairwise judge is not part of zen-v3-gold.</p>"); continue
            if not rs: body.append(f"<h3>{role}</h3><p>no request of this stage in the stored call</p>"); continue
            body.append(f"<h3>{role} ({stage}): {len(rs)} request(s) in this call; showing turn 1 and a mid-call turn</h3>")
            first_sys = next((x.get("system") for x in rs if x.get("system")), "")
            for label, r in (("turn 1", rs[0]), ("mid-call", rs[len(rs) // 2])):
                r = dict(r); r["system"] = r.get("system") or first_sys          # later requests mark `system_repeat` and omit the (unchanged) system text
                gen = f"model {esc(r['model_alias'])} · route {esc(r['provider_kind'])} · temperature {r['temperature']} · max_tokens {r['max_tokens']} · stable_prefix {r.get('stable_prefix')} · params {esc(json.dumps(r['params']))} · tools {len(r.get('tools') or [])}"
                body.append(f"<details><summary><b>{role} · {label}</b> · {gen}</summary>")
                if role == "agent":
                    real_b2 = next((x["request"].get("system") for x in load_requests(b2runs[lang]) if x["request"].get("stage") == "v3_agent" and x["request"].get("system")), None) if lang in b2runs else None
                    b2sys = real_b2 or B2.apply(r["system"], lang)
                    body.append(f"<p class=mut>(b2) system prompt source: {'REAL request of the (b2) arm, same plan (' + b2runs[lang].name + ')' if real_b2 else 'assembled with agent_prompt_b2.apply'}; identical to apply(Control system): <b>{'yes' if (real_b2 is None or real_b2 == B2.apply(r['system'], lang)) else 'NO: DIFFERENCE'}</b></p>")
                    for arm, sysm in (("Control", r["system"]), ("(b2)", b2sys)):
                        body.append(f"<div class=blk><b>{arm} system prompt</b> ({len(sysm)} chars)</div>")
                        for name, seg in blocks_of_agent(sysm): body.append(block_html(name, seg, "", SRC_OF.get(name, [])))
                else:
                    body.append(block_html("system", r["system"], "", [("src/zen/engine/v3.py", r"^CALLER_SYS")] if role == "caller" else []))
                for k, m in enumerate(r["messages"][-3:]):
                    body.append(block_html(f"message {len(r['messages']) - min(3, len(r['messages'])) + k + 1} ({m.get('role')})", m.get("content") if isinstance(m.get("content"), str) else json.dumps(m.get("content"), ensure_ascii=False), "", []))
                if r.get("tools"): body.append(block_html("tool schemas", json.dumps(r["tools"], ensure_ascii=False, indent=1), "", [("src/zen/engine/spec_lines.py", None)]))
                body.append("</details>")
        # control vs b2 diff of the agent system prompt
        sysc = next((p["request"]["system"] for p in rq if p["request"].get("stage") == "v3_agent" and p["request"].get("system")), None)
        if sysc:
            import difflib
            b2 = B2.apply(sysc, lang); d = difflib.unified_diff(sysc.splitlines(), b2.splitlines(), "Control", "(b2)", lineterm="", n=1)
            body.append(f"<h3>Agent prompt diff, Control vs (b2): {lang}</h3><div class=dl><pre>{esc(sysc[-1800:])}</pre><pre>{esc(b2[-2600:])}</pre></div>")
            body.append("<pre>" + "".join(f"<ins>{esc(l)}</ins>\n" if l.startswith("+") and not l.startswith("+++") else f"<del>{esc(l)}</del>\n" if l.startswith("-") and not l.startswith("---") else esc(l) + "\n" for l in d) + "</pre>")
    # adjudicator, auditor, drift check from a wave-1 call
    rq = load_requests(wave["hi-IN"])
    body.append("<h2>Adjudicator, auditor and drift check (stored synthetic call, one example each)</h2>")
    for role, stage in (("adjudicator (3 votes per flag)", "adjudicate"), ("blocking auditor", "audit_gate")):
        rs = [p["request"] for p in rq if p["request"].get("stage") == stage]
        if rs:
            r = rs[0]; body.append(f"<details><summary><b>{role}</b> · model {esc(r['model_alias'])} · route {esc(r['provider_kind'])} · temperature {r['temperature']} · max_tokens {r['max_tokens']}</summary>" + block_html("system", r["system"], "", [("src/zen/engine/adjudicator.py" if stage == "adjudicate" else "src/zen/engine/audit_gate.py", None)])
                        + "".join(block_html("message", m.get("content") if isinstance(m.get("content"), str) else json.dumps(m.get("content")), "", []) for m in r["messages"][-1:]) + "</details>")
    body.append(f"<p><b>Drift check:</b> the adjudicator template above run over the 33 labelled cases ({ref('scripts/adjudicate_drift_run.py')}, labels in the review delta); gate: recall and specificity >= 0.90 (adjudicate/2: recall 0.944, specificity 1.0).</p>")
    # generation parameters per role
    params = [("planner / storyline", "litellm-sonnet", "anthropic route via the proxy", "none (default)", "1500", "thinking: reasoning_budget low", "none", "plain completion"),
              ("caller", "engine-claude-opus", "openai_compat via the proxy (never caches)", "none (default)", "1200", "no thinking", "none (the cached route `engine-claude-opus-cached` is a separate candidate)", "no tools"),
              ("agent", "vertex-gemini-4-neon", "Vertex native", "default", "12000 (GOLD)", "thinking HIGH", "provider implicit caching (hit rate about 40-45%)", "native function calling, grouped parallel function responses, MAX_TOOL_ROUNDS"),
              ("tightener", "vertex-gemini-4-neon", "Vertex native", "default", "8000", "thinking LOW", "none", "no tools"),
              ("adjudicator (x3 votes)", "engine-claude-opus", "openai_compat", "none", "600", "no thinking", "none", "JSON verdict"),
              ("auditor", "engine-claude-opus", "openai_compat", "none", "4000", "no thinking", "none", "JSON findings"),
              ("realism verdict", "code", "n/a", "n/a", "n/a", "n/a", "n/a", "n/a")]
    body.append("<h2>Generation parameters per role</h2><p class=mut>Temperature and top_p are not set by the engine (provider defaults: recorded as None in every request); stop sequences are not used. Values come from the request payloads and profile files; see "
                + ref("configs/providers/profiles.yaml") + " and " + ref("configs/providers/screening.yaml") + ".</p>" + table(params, ["role", "profile", "route", "temperature / top_p", "max tokens", "thinking", "caching layout", "tool-calling mode"]))
    write("2_prompts.html", shell("2 Prompts", "".join(body))); add_search("2_prompts.html", "2 Prompts verbatim", "prompts agent caller tightener adjudicator auditor VOICE_STYLE AGENT_NOTES agent-rules colloquial diff control b2 generation parameters")


# ------------------------------------------------------------------------------------------------------------- 3 GATES / METRICS
def module_digest(path):
    src = (REPO / path).read_text(errors="ignore"); tree = ast.parse(src); doc = ast.get_docstring(tree) or ""
    out = [f"<h3>{ref(path)}</h3><p>{esc(doc[:700])}</p>"]
    rows = []
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            d = (ast.get_docstring(n) or "").split("\n\n")[0][:300]; rows.append([ref(path, n.lineno, label=f"{n.name}:{n.lineno}"), d])
    if rows: out.append(table(rows, ["function", "rule / purpose (docstring)"], raw=True))
    pats = []
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) for t in n.targets):
            seg = ast.get_source_segment(src, n) or ""
            if re.search(r"re\.compile|frozenset|set\(|\[\s*\"|\{\s*\"", seg) and len(seg) < 5000: pats.append(f"L{n.lineno}  {seg}")
    if pats: out.append(f"<details><summary>patterns, word lists and constants in full ({len(pats)})</summary><pre>{esc(chr(10).join(pats))}</pre></details>")
    return "".join(out)


def gates_page():
    body = ["<h1>3. Gates, detectors and metrics</h1><h2>Per-turn and end-of-call gates</h2><p class=mut>Rule text = docstrings; code, patterns and word lists in full (collapsible). KATs: tests that reference the gate (links). Known false-positive classes: from the GOLD final summary and the lessons ledger (section 6).</p>"]
    mods = ["src/zen/engine/v3_turn_gates.py", "src/zen/engine/v2_gates.py", "src/zen/engine/audit_gate.py", "src/zen/engine/adjudicator.py", "src/zen/engine/caller_guard.py", "src/zen/engine/turn_budget.py", "src/zen/engine/call_ending.py",
            "src/zen/engine/question_kinds.py", "src/zen/engine/planted_lines.py", "src/zen/validation/validators.py", "src/zen/simulation/opening.py", "src/zen/simulation/realism_gate.py", "src/zen/engine/derived_date.py"]
    for m in mods:
        if (REPO / m).exists():
            body.append(module_digest(m))
            kats = sorted({str(t.relative_to(REPO)) for t in (REPO / "tests").rglob("test_*.py") if Path(m).stem in t.read_text(errors="ignore")})[:12]
            body.append("<p><b>KATs / tests mentioning this module:</b> " + (", ".join(ref(k) for k in kats) or "none found") + "</p>")
    fp = [["opening/ending/preconditions", "stricter than the model: the engine's own pickup line (void), a closing after a goodbye, ordinal 'one' read as a number"], ["promise / unreturned_outcome", "negations, conditionals, past tense, offers read as promises, already-fulfilled sends, spoken dates read as outcomes"],
          ["repeat_answered / caller_drift", "a planted self-correction read as drift; generic question words"], ["script / validator", "romanised vernacular, English loanwords in native script, localisation leftovers"], ["commitment / read-back detectors", "apologies, past tense, spoken date/time as read-back"]]
    body.append("<h2>Known false-positive classes</h2>" + table(fp, ["gate family", "classes seen (GOLD_FINAL_SUMMARY, lessons)"]))
    ref2 = json.loads((REPO / "registries/linguistic/production_aggregates/ref2_reference_v2.json").read_text()); rr = ref2["reference"]
    rows = []
    for lang in ("hi", "ta"):
        for k, v in rr[lang]["stats"].items():
            if k in ("question_ending_rate", "q_kind_rate.consent", "q_kind_rate.check_in", "q_kind_rate.missing_value", "q_kind_rate.identity", "consent_back_to_back_rate", "unprompted_offer_rate", "agent_words.all.median", "agent_words.all.p90", "caller_words.statement.median", "caller_words.statement.p90", "caller_words.all.median", "caller_words.all.p90", "call_length_turns.median", "call_length_turns.p90"):
                rows.append([lang, k, v.get("value"), v.get("ci95"), v.get("n_calls"), v.get("source_slice"), "pass/fail" if v.get("use_in_pass_fail") else "report-only"])
    defs = [("spotless", "a completed, non-void call whose harness `gates` dict is empty (the blocking audit is one of the gates; adjudicated-cleared flags are not gates)", "scripts/equiv_evaluate.py", r"ok = not g"),
            ("required confirmation before a guarded action", "the agent turn before a mutating tool call (cancel/reschedule/book/schedule/create/update/approve/escalate/close/register/raise/apply) asks the caller to confirm, agree or permit (confirmation-detector/2: English, Hindi, Tamil, Roman or native, with or without '?')", "src/zen/evaluation/confirmation.py", r"^def asks_confirmation"),
            ("guarded action without confirmation", "a mutating tool call whose preceding agent turn is not such a request", "scripts/equiv_evaluate.py", r"guarded_without_confirmation"),
            ("turn-type classifier", "question-mix/2: the kind of the question the agent turn ENDS with, first match wins: safety, check_in, identity, consent, choice, missing_value, other (statement = no '?')", "src/zen/evaluation/question_mix.py", r"^def kind"),
            ("back-to-back consent", "two consecutive agent turns that both end in a consent-kind question", "src/zen/evaluation/ref2_metrics.py", r"consent_b2b"),
            ("unprompted offer", "a consent-kind turn whose closing clause offers send / callback / connect while the caller's previous turn did not ask for it", "src/zen/evaluation/ref2_metrics.py", r"offers_unprompted"),
            ("question-ending rate", "agent turns ending with '?' over agent turns", "src/zen/evaluation/ref2_metrics.py", r"q_end"),
            ("caller statement length", "words per caller turn of function 'statement' (not acknowledgement, not silence), measured on the STT output", "src/zen/evaluation/ref2_metrics.py", r"caller_fn"),
            ("application-verified plant", "a planted beat counts only if done; an stt_confusion only if the channel applied the corruption (side.planted_applied)", "scripts/rescore_plant_realisation.py", r"application_verified"),
            ("realism verdict", "realism-verdict/1: a statistic breaches when outside its production band widened by one half-width; UNREALISTIC = 3+ breaches or 2+ core (question_ending_rate, consent_back_to_back_rate, agent_words.all.p90, caller_words.statement.p90)", "src/zen/evaluation/realism_verdict.py", r"^def verdict"),
            ("coverage credit", "coverage-control/1: per sub-axis exposable / aimed / realised / measurable / counted / paid-for; credit only from verified items of accepted calls", "src/zen/engine/coverage_control.py", r"^def "),
            ("₹ per spotless trace", "total engine-basis cost of all calls of the arm (all roles, retries, audit, adjudication) x 96 / spotless count (price table: section 5)", "scripts/equiv_evaluate.py", r"inr_per_spotless")]
    body.append("<h2>Metric definitions (code-level)</h2>" + table([[n, d, ref(p, loc(p, pat))] for n, d, p, pat in defs], ["metric", "definition", "code"], raw=True))
    body.append("<h2>REF-2 production reference (aggregates only; values, 95% CI, n, slice)</h2>" + table(rows, ["lang", "statistic", "value", "ci95", "n calls", "source slice", "use"]))
    pre = json.loads((REPO / "docs/experiments/equiv_b2/PREREGISTRATION.json").read_text()); ad = json.loads((REPO / "docs/experiments/equiv_b2/PREREGISTRATION_ADDENDUM_1.json").read_text()) if (REPO / "docs/experiments/equiv_b2/PREREGISTRATION_ADDENDUM_1.json").exists() else {}
    body.append("<h2>The equivalence evaluator</h2><p>" + ref("scripts/equiv_evaluate.py") + "</p><h3>Pre-registration (written before the run)</h3><pre>" + esc(json.dumps({k: v for k, v in pre.items() if k != "definitions"}, indent=1, ensure_ascii=False)) + "</pre><h3>Addendum 1 (before the first paid call)</h3><pre>" + esc(json.dumps(ad, indent=1, ensure_ascii=False)) + "</pre>"
                + "<h3>Early-stop rule, verdict logic and statistics</h3>" + table([["early stop", f"after {10} complete pairs per arm: stop if (b2) has any hard-gate hit in an accepted call, or (b2) spotless <= Control spotless - 3", ref("scripts/equiv_evaluate.py", loc("scripts/equiv_evaluate.py", "early stop on the first 10"))],
                                                                    ["spotless bound", "one-sided 90% Wilson lower bound (z = 1.2816) of the (b2) spotless rate >= floor - 0.10 = 0.483", ref("scripts/equiv_evaluate.py", loc("scripts/equiv_evaluate.py", "^def wilson_lb"))],
                                                                    ["pairing", "arms are paired by plan id; only plans with both arms completed enter the metrics", ref("scripts/equiv_evaluate.py", loc("scripts/equiv_evaluate.py", "pairs = sorted"))],
                                                                    ["verdict", "REJECT if the early stop fires or any criterion fails on 40 complete pairs; ADOPT-ELIGIBLE (owner go required) if all pass; otherwise INCOMPLETE / RUNNING", ref("scripts/equiv_evaluate.py", loc("scripts/equiv_evaluate.py", "verdict = "))]], ["item", "rule", "code"], raw=True))
    write("3_gates_metrics.html", shell("3 Gates and metrics", "".join(body))); add_search("3_gates_metrics.html", "3 Gates and metrics", "gates detectors regexes word lists KATs metrics spotless required confirmations turn-type back-to-back unprompted offer realism verdict REF-2 coverage evaluator pre-registration early stop")


# ------------------------------------------------------------------------------------------------------------- 4 REGISTRIES
def registries_page():
    def ver(p):
        t = (REPO / p).read_text(errors="ignore"); m = re.search(r'"?version"?\s*[:=]\s*"?([\w./-]+)', t); return m.group(1) if m else "–"
    items = [("Colloquial skills (hi, ta)", ["registries/linguistic/skills/hi-IN.yaml", "registries/linguistic/skills/ta-IN.yaml", "registries/linguistic/skill_layers.yaml"], "agent (all shared/agent/domain skills + 23-24 register examples) and caller (shared layer slice)", "agent ≈ 1,200 (hi) / ≈ 2,000 (ta) tokens; caller slice ≤ 1,500 chars", "used: guidance.py:for_agent / for_customer (engine/v3.py:287-288)"),
             ("REF-2 reference", ["registries/linguistic/production_aggregates/ref2_reference_v2.json"], "turn_budget.py (call-length budget), realism verdict, metrics; b2: the hi aggregate line", "0 (code); b2 hi line ≈ 100", "used in code; in a prompt only in the b2 arm"),
             ("Agent turn-function reference", ["registries/linguistic/agent_turn_function_reference_v1.json"], "tightener length caps (v3_turn_gates.function_cap)", "0", "used (code); its all-domain question-ending rates are NOT in any prompt (slice rule)"),
             ("Caller cadence", ["registries/linguistic/production_aggregates/caller_cadence_v1.json"], "caller prompt line (author_mode.caller_cadence_line)", "≈ 100", "used"),
             ("Caller length buckets", ["registries/linguistic/production_aggregates/caller_realism_v2.json"], "caller length band + style paragraph (caller_realism.py), only with ZEN_CALLER_REALISM=1", "≈ 100 + ≈ 15/turn", "used (env flag, on in the screening and equivalence environments)"),
             ("Consent and stop-word lists", ["registries/linguistic/stopwords_and_consent.yaml"], "validators.py (stopwords only)", "0", "the `consent` list is connected but UNUSED"),
             ("Situation patterns / call mix", ["registries/linguistic/production_aggregates/situation_patterns_v1.json", "registries/linguistic/production_aggregates/call_mix_v1.json"], "planner (production_rates.py, call_mix.py)", "0", "used (code)"),
             ("Script policy / STT", ["registries/linguistic/script_policies.yaml", "registries/linguistic/stt_confusions_v2.yaml", "registries/linguistic/stt_production_formats.yaml", "registries/linguistic/production_aggregates/stt_confusion_pairs_v1.json", "registries/linguistic/production_aggregates/stt_script_profile_v1.json"], "STT channel (simulation/stt_channel.py, stt_profile.py)", "0", "used (code)"),
             ("Loanword map / English domain terms", ["registries/linguistic/l2_loanword_map.yaml", "registries/linguistic/english_domain_terms.yaml"], "loanword normaliser (agent output), STT profile", "0", "used (code)"),
             ("Evaluation tiers, exposure map, checks", ["registries/evaluation/v2_tiers.yaml", "registries/evaluation/exposure_map.yaml", "registries/evaluation/quality_floor.yaml"], "planner, coverage control, floor and evaluator", "0", "used (code); quality_floor.yaml: evaluator"),
             ("Domain registry (tools, scenarios, policies)", ["registries/domains/automotive"], "world builder, sandbox, SOP business prompt", "business prompt + tool spec in the agent prompt", "used"),
             ("Never loaded by the engine", ["registries/linguistic/interaction_intelligence_v1.json", "registries/linguistic/cross_language_universals_v1.json", "registries/linguistic/correction_features.json"], "no loader in src", "0", "UNUSED (analysis scripts only)"),
             ("Off by default", ["registries/empirical/automotive_aggregates_v1.json"], "knowledge_block (ZEN_PROD_KNOWLEDGE, customer side only)", "0 (≈ 60 if on)", "connected but OFF")]
    rows = []
    for n, fs, role, tok, st in items:
        hs = []
        for p in fs:
            f = REPO / p
            if f.is_file(): hs.append(f"{ref(p)} v{esc(ver(p))} sha {hashlib.sha256(f.read_bytes()).hexdigest()[:12]}")
            elif f.is_dir(): hs.append(f"{ref(p + '/tools.yaml') if (f / 'tools.yaml').exists() else esc(p)} ({len(list(f.rglob('*.yaml')))} yaml)")
            elif (MAIN / p).is_file(): hs.append(f"{esc(p)} (private aggregate, linked at test time, not in the repo or the export; content not published) sha {hashlib.sha256((MAIN / p).read_bytes()).hexdigest()[:12]}")
            else: hs.append(esc(p) + " (not in this commit)")
        rows.append([n, "<br>".join(hs), role, tok, st])
    body = ["<h1>4. Data and registries used at runtime</h1>" + table(rows, ["resource", "file, version, hash", "loaded by (role)", "tokens contributed", "status"], raw=True)]
    wf = [("world builder", "src/zen/engine/v3.py", r"^def prepare_world"), ("situation", "src/zen/simulation/situation.py", r"^def build"), ("record remap / variation", "src/zen/simulation/author_mode.py", r"^def remap_ids|^def vary_records"), ("sandbox", "src/zen/environment/sandbox.py", r"^class "),
          ("tool handlers", "src/zen/environment/sandbox.py", r"def .*tool|handler"), ("tool registry", "registries/domains/automotive/tools.yaml", None), ("planted faults", "src/zen/simulation/author_mode.py", r"FAULT_REASON"), ("STT channel", "src/zen/engine/v3.py", r"^class Channel"),
          ("STT channel rules", "src/zen/simulation/stt_channel.py", r"^def channel"), ("number normaliser (digits and lakh/crore scales)", "src/zen/simulation/stt_channel.py", r"^def digits"), ("script profile", "src/zen/simulation/stt_profile.py", r"^def apply"), ("loanword normaliser", "src/zen/simulation/loanword_normaliser.py", r"^def "),
          ("confusion application (beat-verify/3)", "src/zen/engine/v3.py", r"applied: bool")]
    body.append("<h2>World builder, sandbox, STT channel (code pointers)</h2><p>Records, ids, prices and faults are produced in code from the domain registry and the plan seed (no model). A planted STT confusion is applied by <code>Channel.realise</code> only when the clean value occurs literally in the recognised text; the beat is done only when applied. Script mode per call comes from the STT profile (production mix).</p>"
                + table([[n, ref(p, loc(p, pat) if pat else None) if (REPO / p).exists() else esc(p) + " (path not found)"] for n, p, pat in wf], ["component", "code"], raw=True))
    write("4_registries.html", shell("4 Registries", "".join(body))); add_search("4_registries.html", "4 Data and registries", "colloquial skills skill_layers REF-2 caller cadence consent stopword situation patterns script policy STT confusions tools scenarios world builder sandbox number normaliser QUALITY_FLOOR connected unused")


# ------------------------------------------------------------------------------------------------------------- 5 PROTOCOL
def protocol_page():
    import yaml
    prof = yaml.safe_load((REPO / "configs/providers/profiles.yaml").read_text())["profiles"]; rows = []
    for n in ("litellm-sonnet", "engine-claude-opus", "engine-claude-opus-cached", "vertex-gemini-4-neon", "litellm-sonnet"):
        p = prof.get(n) or {}; pr = p.get("pricing") or {}
        rows.append([n, p.get("provider"), p.get("model"), pr.get("input_per_mtok") or pr.get("input"), pr.get("cached_input_per_mtok") or pr.get("cached"), pr.get("cache_write_per_mtok") or pr.get("write"), pr.get("output_per_mtok") or pr.get("output"), pr.get("source") or ("assumed: Vertex returns no cost" if "vertex" in n else "list price / engine table (Opus 25% above proxy-reported)")])
    inv = json.loads(Path(os.environ.get("INVENTORY_JSON", "/dev/null")).read_text()) if os.environ.get("INVENTORY_JSON") and Path(os.environ["INVENTORY_JSON"]).exists() else None
    body = ["<h1>5. Run protocol and costs</h1><h2>Protocol</h2>" + table([
        ["preflight", "committed clean tree; registries and prompt hashes; per-setting role-config hashes (arms differ only as intended); opening gate on every pickup line; caller-view sync for every plan", ref("scripts/screen_preflight.py")],
        ["model check (canary)", "each profile answers a probe; routing `expect` (model group, api base, deployment id) enforced; cap $0.05 per check batch; a failing check drops the setting, never swaps it", ref("src/zen/providers/canary.py")],
        ["drift check", "adjudicate/2 over 33 labelled cases, recall and specificity >= 0.90, reused while the adjudicator version is unchanged", ref("scripts/adjudicate_drift_run.py")],
        ["governor", "all-in spend cap across ledger dirs (`ZEN_BUDGET_LEDGER_DIRS`), projection stop, hard stop at the cap; in-flight spend counted", ref("scripts/v2_run.py", loc("scripts/v2_run.py", "budget-usd"))],
        ["early stop", "equivalence test: after 10 complete pairs (see section 3)", ref("scripts/equiv_evaluate.py")],
        ["void / re-run", "a call rejected only by an engine-chosen pickup line is void: kept in the record, re-run with a new id", ref("scripts/screen_stage1.py", loc("scripts/screen_stage1.py", "^def classify"))]], ["step", "rule", "code"], raw=True)]
    body.append("<h2>Price table (engine basis; ₹ = $ × 96)</h2><p class=mut>Opus is priced 25% above the proxy-reported price in the engine table (measured ratio 0.800 on 33 requests); Vertex prices are ASSUMED (Vertex returns no cost). Historical accounting is not revised.</p>"
                + table(rows, ["profile", "provider", "model", "input $/Mtok", "cached input", "cache write", "output $/Mtok", "price source"]))
    body.append("<h2>Cost formulas</h2><pre>cost_usd (row) = input_uncached*p_in + cached*p_cached + cache_write*p_write + (output + reasoning)*p_out    [per request, engine price table]\ncall cost = sum of its request rows (all roles, retries, tightener, audit, adjudication)\n₹ per spotless = (sum of the arm's call costs) * 96 / spotless calls\nprovider-reported cost = proxy header x-litellm-response-cost where present (Opus judge calls: ratio 0.800); absent for Vertex and for the cached caller route</pre>")
    body.append("<h2>Ledger and event fields</h2><p>Every field recorded per run, call, turn and event (387 fields): the inventory page at <a href='/handoff/followup/INVENTORY.html'>handoff/followup/INVENTORY.html</a> on the same viewer base.</p><p>Ledger row fields: " + ", ".join(f"<code>{k}</code>" for k in ["ts", "alias", "model", "served_model", "profile", "stage", "role", "ref", "attempt", "retry_index", "input_tokens", "cached_tokens", "cache_write_tokens", "output_tokens", "reasoning_tokens", "cost_usd", "cost_inr", "latency_ms", "finish", "usage_estimated", "identity", "request_hash"]) + f" (writer: {ref('src/zen/providers/base.py', loc('src/zen/providers/base.py', 'class Ledger'))}).</p>")
    write("5_protocol_costs.html", shell("5 Protocol and costs", "".join(body))); add_search("5_protocol_costs.html", "5 Run protocol and costs", "preflight canary governor early stop ledger cost formulas price table assumed Vertex")


# ------------------------------------------------------------------------------------------------------------- 6 KNOWN ISSUES
def issues_page():
    ls = [json.loads(l) for l in (REPO / "docs/lessons/LESSONS.jsonl").read_text().splitlines() if l.strip()]
    rows = []
    for l in ls:
        ev = "; ".join(str(e) for e in (l.get("evidence") or [])[:3])[:200]; enf = ", ".join(l.get("enforced_by") or [])[:200]
        rows.append([l["id"], l["date"], l["category"], l["what_failed"][:420], l["root_cause"][:300], f"{l['safeguard'].get('kind')}: {l['safeguard'].get('description', '')[:240]}", l["status"], ev + (" | " + enf if enf else "")])
        add_search("6_known_issues.html#" + l["id"], l["id"] + " " + l["category"], l["what_failed"] + " " + l["root_cause"])
    amend = sorted(f for f in sh("git", "ls-files", "docs/amendments").splitlines() if f.endswith(".md"))
    bl = (REPO / "docs/V3_BACKLOG.md").read_text()
    st = (REPO / "docs/STATUS_2026-12-02.md").read_text(); m = re.search(r"\*\*Known unfixed bugs.*?(?=\n## 6|\Z)", st, re.S)
    body = ["<h1>6. Known issues</h1><h2>Open defects (from the status report)</h2><pre>" + esc((m.group(0) if m else "see docs/STATUS_2026-12-02.md section 5")[:4000]) + "</pre>"
            + "<p>Linked code: stt_confusion application " + ref("src/zen/engine/v3.py", loc("src/zen/engine/v3.py", r"applied: bool")) + "; agent over-asking prompts " + ref("src/zen/simulation/engine.py", loc("src/zen/simulation/engine.py", "^VOICE_STYLE")) + ", " + ref("src/zen/engine/v3.py", loc("src/zen/engine/v3.py", "^AGENT_NOTES")) + "; caller length bands " + ref("src/zen/simulation/caller_realism.py", loc("src/zen/simulation/caller_realism.py", "^def length_band")) + ".</p>",
            f"<h2>Lessons ledger ({len(ls)} entries)</h2>" + table(rows, ["id", "date", "category", "what failed", "root cause", "safeguard", "status", "evidence / enforced by"]),
            f"<h2>Amendments ({len(amend)})</h2><ul>" + "".join(f"<li>{ref(a)}</li>" for a in amend) + "</ul>", f"<h2>V3 backlog</h2><p>{ref('docs/V3_BACKLOG.md')}</p><pre>{esc(bl[:6000])}</pre>"]
    write("6_known_issues.html", shell("6 Known issues", "".join(body))); add_search("6_known_issues.html", "6 Known issues", "open defects lessons amendments V3 backlog")


def index_page(n_src, withheld, windows, pages):
    cards = "".join(f'<li><a href="{u}">{esc(t)}</a></li>' for u, t in NAV[1:])
    body = (f"<h1>Implementation dossier</h1><p>For external review: check and fix the engine from these pages alone. Every code reference opens a read-only source view (line numbers, anchors) at commit <b>{COMMIT}</b> ({esc(COMMIT_FULL)}). Gate-suite <b>{esc(GATE)}</b>. Generated {GENERATED}. Search box in the header.</p><ul>{cards}</ul>"
            f"<p class=mut>{n_src} source files rendered; production-overlap check: {windows} matching 6-word window(s) found and redacted on {pages} page(s) (list in <a href='REDACTIONS.json'>REDACTIONS.json</a>, counts only); {withheld} page(s) still withheld after redaction. Data: synthetic only; no production text; read-only; no model calls. Build: <code>scripts/build_dossier.py</code>.</p>"
            f"<p>Related: <a href='/monitor/watch.html?run=equiv-b2'>live monitor</a> · <a href='/handoff/index.html'>handoff</a> · <a href='/handoff/followup/INVENTORY.html'>field inventory</a>.</p>")
    write("index.html", shell("Index", body)); add_search("index.html", "Dossier index", "implementation dossier pipeline prompts gates metrics registries protocol costs known issues")


def main():
    global OUT
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="docs/review/dossier"); a = ap.parse_args()
    OUT = REPO / a.out
    if OUT.exists():
        import shutil; shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    files = source_files(); SRC_SET.update(files)
    for pg, fn in (("1_pipeline.html", pipeline_page), ("2_prompts.html", prompts_page), ("3_gates_metrics.html", gates_page), ("4_registries.html", registries_page), ("5_protocol_costs.html", protocol_page), ("6_known_issues.html", issues_page)):
        CUR["page"] = pg; fn()
    build_sources(files)
    # production-overlap gate on the RAW text (tags and line numbers would break the 6-word windows): withhold any page whose raw text has a hit, and count it
    import tempfile
    stage = Path(tempfile.mkdtemp(prefix="dossier_overlap_")); mapping = {}
    for f in OUT.rglob("*.html"):
        rel = f.relative_to(OUT).as_posix()
        if rel.startswith("src/"):
            raw = redact((REPO / rel[4:-5]).read_text(errors="replace"))
        else:
            raw = html.unescape(re.sub(r"<[^>]+>", "\n", f.read_text()))
        t = stage / (hashlib.sha1(rel.encode()).hexdigest() + ".txt"); t.write_text(raw); mapping[t.name] = f
    r = subprocess.run([sys.executable, str(REPO / "scripts/prod_overlap_check.py"), str(stage), "--json", str(stage / "_overlap.json")], capture_output=True, text=True, cwd=REPO)
    hits = []
    try: hits = [Path(h.get("file") or h.get("path") or h).name for h in json.loads((stage / "_overlap.json").read_text()).get("files", [])]
    except Exception:
        hits = [Path(l.split()[1]).name for l in r.stdout.splitlines() if l.strip().startswith("HIT")]
    withheld = 0; withheld_list = []
    for h in hits:
        f = mapping.get(h)
        if f and f.exists():
            rel = f.relative_to(OUT).as_posix(); withheld_list.append(rel)
            f.write_text(shell("withheld", "<h1>Withheld</h1><p>This page matched the local production-overlap check (counts only, no text). It is excluded from the dossier; the source file remains in the repository.</p>", rel.count("/"))); withheld += 1
    import shutil; shutil.rmtree(stage, ignore_errors=True)
    (OUT / "REDACTIONS.json").write_text(json.dumps({"words_redacted": REDACT["count"], "windows": REDACT["windows"], "pages_with_redactions": len(REDACTIONS), "by_page_windows": REDACTIONS}, indent=1))
    (OUT / "WITHHELD.txt").write_text("\n".join(withheld_list) + ("\n" if withheld_list else ""))
    index_page(len(files), withheld, REDACT["windows"], len(REDACTIONS))
    (OUT / "search.json").write_text(json.dumps(SEARCH, ensure_ascii=False)); print(json.dumps({"redacted_windows": REDACT["windows"], "out": str(OUT), "source_files": len(files), "search_entries": len(SEARCH), "withheld_by_overlap": withheld, "commit": COMMIT, "gate_suite": GATE}))


if __name__ == "__main__":
    main()
