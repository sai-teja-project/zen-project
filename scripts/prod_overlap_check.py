"""prod-overlap-check/1 (privacy incident #3). LOCAL ONLY: no network, no model. Builds 6-word sequences from production CALL TURNS
in ~/zen_private_prod (customer and agent speech; system prompts excluded, and prompt sequences removed from both sets) and reports
every file under <dir> that shares any of them. Prints paths and counts only, never text. Exit 1 on any hit.
Usage: prod_overlap_check.py <dir> [--json out.json]"""
import json, pathlib, re, sys

W = re.compile(r"[\wऀ-෿]+")
TEXT = (".json", ".jsonl", ".md", ".txt", ".yaml", ".yml", ".csv", ".log", ".py", ".html", ".sh", ".js", ".css", ".toml", ".cfg", ".ini", ".out", "")


def grams(s: str, n: int = 6) -> set:
    t = W.findall(s.lower()); return {" ".join(t[i:i + n]) for i in range(len(t) - n + 1)}


FORMULAIC_MIN_CALLS = int(__import__("os").environ.get("ZEN_OVERLAP_FORMULAIC", "0"))


def production_grams(root: pathlib.Path):
    cust, agent, prompt = set(), set(), set(); seen = __import__("collections").Counter()
    def role(r):
        r = (r or "").lower(); return "system" if r == "system" else "cust" if r in ("user", "customer", "caller", "human") else "agent"
    for f in list(root.glob("*.jsonl")) + list(root.glob("*/*.jsonl")):
        for line in f.read_text(errors="ignore").splitlines():
            try: d = json.loads(line)
            except Exception: continue
            if not isinstance(d, dict): continue
            call = set()
            for key in ("chat_history", "turns", "messages", "transcript", "conversation"):
                for t in d.get(key) or []:
                    if isinstance(t, dict): txt, r = t.get("content") or t.get("text") or "", role(t.get("role") or t.get("speaker"))
                    else: txt, r = str(t), "agent"
                    if isinstance(txt, str):
                        g = grams(txt); (prompt if r == "system" else cust if r == "cust" else agent).update(g)
                        if r != "system": call |= g
            for key in ("evidence", "quotes", "examples"):
                for t in d.get(key) or []:
                    if isinstance(t, str): cust.update(grams(t))
            seen.update(call)
    formulaic = {g for g, n in seen.items() if FORMULAIC_MIN_CALLS and n >= FORMULAIC_MIN_CALLS}
    return cust - prompt - formulaic, agent - prompt - formulaic, len(prompt), len(formulaic)


def main(argv):
    d = pathlib.Path(argv[0]); P = pathlib.Path.home() / "zen_private_prod"
    cust, agent, np_, nf = production_grams(P)
    if not cust and not agent: print("BLOCKED: no production call turns found to compare against"); return 1
    rows = []
    for p in sorted(d.rglob("*")):
        rel = p.relative_to(d)
        if ".git" in rel.parts or not p.is_file() or p.suffix.lower() not in TEXT: continue
        g = grams(p.read_text(errors="ignore"))
        c, a = len(g & cust), len(g & agent)
        if c or a: rows.append({"path": str(rel), "customer": c, "agent": a})
    if "--json" in argv: pathlib.Path(argv[argv.index("--json") + 1]).write_text(json.dumps(rows, indent=1))
    for r in rows: print(f"  HIT {r['path']}  customer={r['customer']} agent={r['agent']}")
    print(f"prod-overlap: {len(rows)} files with hits (reference: {len(cust)} customer, {len(agent)} agent 6-grams; {np_} prompt 6-grams excluded; {nf} formulaic 6-grams excluded, seen in >= {FORMULAIC_MIN_CALLS} production calls)")
    return 1 if rows else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
