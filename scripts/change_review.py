"""change-review/1 (owner rule 2026-11-30): a private review page for each amendment or fix, built BEFORE committing.
Per changed file: a side-by-side diff with line numbers (diff2html, bundled locally). For test files: every test added, modified or removed,
with what it asserts before and after and why. Any loosened assertion, changed expected value, deleted case or added skip/xfail is flagged
red, and the build FAILS unless the config gives that test a justification and evidence. For gate code: rule versions before and after and
the covering KATs. The test-suite result (passed, failed, skipped) compared with the previous commit, from junit XML files.
Large fixture JSONs (copies of stored calls) are listed with size and sha256, and their source is verified, instead of being diffed.
Usage: change_review.py <config.json> <out_dir>     (config: see docs/reviews/*.json)"""
from __future__ import annotations

import ast, hashlib, html, json, re, subprocess, sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
WT = "WORKTREE"
FIXTURE = re.compile(r"^tests/.*\.json$")
RULE = re.compile(r"\b([a-z][a-z_-]+/\d+(?:\.\d+)?)\b")


def git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, check=True).stdout


def show(rev: str, path: str) -> str | None:
    if rev == WT:
        p = REPO / path
        return p.read_text(encoding="utf-8", errors="replace") if p.exists() else None
    try:
        return git("show", f"{rev}:{path}")
    except subprocess.CalledProcessError:
        return None


def changed(base: str, head: str, exclude: list[str]) -> list[tuple[str, str]]:
    if head == WT:
        out = [(l.split("\t")[0][0], l.split("\t")[-1]) for l in git("diff", "--name-status", base).splitlines() if l]
        out += [("A", p) for p in git("ls-files", "--others", "--exclude-standard").splitlines() if p]
    else:
        out = [(l.split("\t")[0][0], l.split("\t")[-1]) for l in git("diff", "--name-status", base, head).splitlines() if l]
    return [(s, p) for s, p in out if p not in exclude]


def unified(base: str, head: str, path: str) -> str:
    a, b = show(base, path), show(head, path)
    import difflib
    al = (a or "").splitlines(keepends=True); bl = (b or "").splitlines(keepends=True)
    hdr = f"diff --git a/{path} b/{path}\n" + ("new file mode 100644\n" if a is None else "deleted file mode 100644\n" if b is None else "")
    body = "".join(difflib.unified_diff(al, bl, "/dev/null" if a is None else f"a/{path}", "/dev/null" if b is None else f"b/{path}", n=3))
    return (hdr + body.replace("\\ No newline at end of file\n", "")).replace(str(Path.home()), "~")   # pre-publish scan: no home paths


# ---- tests --------------------------------------------------------------------------------------------------------------------------
def tests_in(src: str | None) -> dict[str, dict]:
    if not src: return {}
    out = {}
    try: tree = ast.parse(src)
    except SyntaxError: return {}
    lines = src.splitlines()
    def add(fn, prefix=""):
        seg = "\n".join(lines[fn.lineno - 1 - len(fn.decorator_list):fn.end_lineno])
        asserts = ["\n".join(lines[n.lineno - 1:n.end_lineno]).strip() for n in ast.walk(fn) if isinstance(n, ast.Assert)]
        decos = [ast.get_source_segment(src, d) or "" for d in fn.decorator_list]
        out[prefix + fn.name] = {"src": seg, "asserts": asserts, "doc": (ast.get_docstring(fn) or "").strip(), "decorators": decos,
                                 "line": fn.lineno}
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_"): add(n)
        elif isinstance(n, ast.ClassDef) and n.name.startswith("Test"):
            for m in n.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.name.startswith("test_"): add(m, n.name + "::")
    return out


def weakening(old: dict | None, new: dict | None) -> list[str]:
    """reasons a change must be flagged red (empty = pure addition or untouched)."""
    if old and not new: return ["test removed"]
    if not old: return []
    why = []
    gone = [a for a in old["asserts"] if a not in new["asserts"]]
    if gone: why.append(f"{len(gone)} assertion(s) changed or removed (expected value changed or loosened)")
    if any(re.search(r"skip|xfail", d) for d in new["decorators"]) and not any(re.search(r"skip|xfail", d) for d in old["decorators"]):
        why.append("skip/xfail added")
    if re.search(r"pytest\.(skip|xfail)\(", new["src"]) and not re.search(r"pytest\.(skip|xfail)\(", old["src"]):
        why.append("pytest.skip/xfail call added")
    po = sum(1 for d in old["decorators"] if "parametrize" in d); pn = sum(1 for d in new["decorators"] if "parametrize" in d)
    if po and old["decorators"] != new["decorators"]:
        why.append("parametrize cases changed (check for deleted cases)")
    return why


def test_rows(base: str, head: str, path: str, notes: dict) -> list[dict]:
    o, n = tests_in(show(base, path)), tests_in(show(head, path))
    rows = []
    for name in sorted(set(o) | set(n), key=lambda k: (n.get(k) or o.get(k))["line"]):
        a, b = o.get(name), n.get(name)
        status = "added" if not a else "removed" if not b else "modified" if a["src"] != b["src"] else None
        if not status: continue
        tid = f"{path}::{name}"; red = weakening(a, b); note = notes.get(tid) or {}
        if red and not (note.get("justification") and note.get("evidence")):
            raise SystemExit(f"REFUSED: {tid} is weakened/changed ({'; '.join(red)}) and has no justification + evidence in the config")
        rows.append({"id": tid, "file": path, "name": name, "status": status, "red": red,
                     "before": {"doc": (a or {}).get("doc", ""), "asserts": (a or {}).get("asserts", [])},
                     "after": {"doc": (b or {}).get("doc", ""), "asserts": (b or {}).get("asserts", [])},
                     "what": note.get("what", ""), "why": note.get("why", ""), "justification": note.get("justification", ""),
                     "evidence": note.get("evidence", "")})
    return rows


# ---- test runs ----------------------------------------------------------------------------------------------------------------------
def junit(path: str | None) -> dict | None:
    if not path or not Path(path).exists(): return None
    root = ET.parse(path).getroot(); cases = {}; skips = []
    for tc in root.iter("testcase"):
        cid = f"{tc.get('classname')}::{tc.get('name')}"
        st = "failed" if tc.find("failure") is not None else "error" if tc.find("error") is not None else \
             "skipped" if tc.find("skipped") is not None else "passed"
        cases[cid] = st
        if st == "skipped": skips.append({"test": cid, "reason": (tc.find("skipped").get("message") or "").strip()})
    tot = {k: sum(1 for v in cases.values() if v == k) for k in ("passed", "failed", "error", "skipped")}
    tot["total"] = len(cases); tot["time_s"] = round(sum(float(s.get("time") or 0) for s in root.iter("testsuite")), 1)
    return {"totals": tot, "cases": cases, "skips": skips}


def compare(prev: dict | None, cur: dict | None) -> dict:
    if not prev or not cur: return {}
    p, c = prev["cases"], cur["cases"]
    return {"new_tests": sorted(set(c) - set(p)), "removed_tests": sorted(set(p) - set(c)),
            "status_changed": sorted(f"{k}: {p[k]} -> {c[k]}" for k in set(p) & set(c) if p[k] != c[k])}


# ---- gate versions ------------------------------------------------------------------------------------------------------------------
def rule_versions(base: str, head: str, path: str) -> dict:
    a, b = show(base, path) or "", show(head, path) or ""
    va = re.findall(r'^\s*VERSION\w*\s*=\s*"([^"]+)"', a, re.M); vb = re.findall(r'^\s*VERSION\w*\s*=\s*"([^"]+)"', b, re.M)
    d = unified(base, head, path).splitlines()
    added = sorted({m for l in d if l.startswith("+") and not l.startswith("+++") for m in RULE.findall(l)})
    removed = sorted({m for l in d if l.startswith("-") and not l.startswith("---") for m in RULE.findall(l)})
    return {"VERSION_before": va, "VERSION_after": vb, "rule_ids_in_added_lines": added, "rule_ids_in_removed_lines": removed}


def fixture_row(base: str, head: str, status: str, path: str, sources: dict) -> dict:
    b = show(head, path); raw = (b or "").encode()
    row = {"path": path, "status": status, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()[:16] if b else None}
    if "/seeded_" in path: row["verbatim_copy"] = "seeded"; row["source"] = "labelled seeded test copy (validation part 2)"
    src = sources.get(path)
    if src:
        sp = Path(src).expanduser()
        row["source"] = src.replace(str(Path.home()), "~")
        row["verbatim_copy"] = sp.exists() and hashlib.sha256(sp.read_bytes()).hexdigest() == hashlib.sha256(raw).hexdigest()
    return row


def build(cfg: dict, out: Path) -> dict:
    data = {"title": cfg["title"], "generated": cfg.get("generated"), "sections": [], "runs": [], "notes": cfg.get("notes", []),
            "detector_changes": cfg.get("detector_changes")}       # detector reviews: loosening a detector is not a weakened test
    if cfg.get("lessons", True) and (REPO / "docs/lessons/LESSONS.jsonl").exists():     # lessons loop (owner 2026-12-01): ledger summary on every review page
        sys.path.insert(0, str(REPO / "scripts")); import lessons_report as _LR
        data["lessons"] = _LR.report(_LR.load())
    prev = None
    for r in cfg.get("runs", []):
        j = junit(r.get("junit")); data["runs"].append({"label": r["label"], "rev": r["rev"], "totals": (j or {}).get("totals"),
                                                         "vs_previous": compare(prev, j), "note": r.get("note", ""),
                                                         "skips": (j or {}).get("skips", []) if r.get("list_skips") else []}); prev = j or prev
    for s in cfg["sections"]:
        files, fixtures, tests, gates = [], [], [], []
        only, skip = tuple(s.get("only", [])), tuple(s.get("skip", []))
        for st, p in changed(s["base"], s["head"], cfg.get("exclude", [])):
            if (only and not p.startswith(only)) or (skip and p.startswith(skip)): continue
            if p.startswith("vendor/"):                                   # third-party bundle: listed with its hash, not diffed
                fixtures.append(fixture_row(s["base"], s["head"], st, p, {})); continue
            if FIXTURE.match(p) and p not in cfg.get("diff_json", []):
                fixtures.append(fixture_row(s["base"], s["head"], st, p, cfg.get("fixture_sources", {}))); continue
            files.append({"path": p, "status": st, "diff": unified(s["base"], s["head"], p)})
            if p.startswith("tests/") and p.endswith(".py"): tests += test_rows(s["base"], s["head"], p, cfg.get("test_notes", {}))
            if p.startswith(("src/zen/engine/", "src/zen/validation/", "src/zen/simulation/")) and p.endswith(".py"):
                gates.append({"path": p, **rule_versions(s["base"], s["head"], p)})
        data["sections"].append({**{k: s[k] for k in ("id", "title", "base", "head")}, "summary": s.get("summary", ""),
                                 "rules": s.get("rules", []), "files": files, "fixtures": fixtures, "tests": tests, "gates": gates})
    out.mkdir(parents=True, exist_ok=True)
    v = REPO / "vendor/diff2html-3.4.48"                       # diff2html bundled locally (MIT), inlined into the page
    page = (REPO / "scripts/change_review_template.html").read_text()
    page = page.replace("/*__D2H_CSS__*/", (v / "diff2html.min.css").read_text().replace("</", "<\\/"))
    page = page.replace("/*__D2H_JS__*/", (v / "diff2html.min.js").read_text().replace("</script", "<\\/script"))
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / "data.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return data


if __name__ == "__main__":
    cfg = json.loads(Path(sys.argv[1]).read_text())
    d = build(cfg, Path(sys.argv[2]))
    for s in d["sections"]:
        print(s["id"], "files", len(s["files"]), "fixtures", len(s["fixtures"]), "tests", len(s["tests"]),
              "red", [t["id"] for t in s["tests"] if t["red"]])
    for r in d["runs"]: print(r["label"], r["totals"])
