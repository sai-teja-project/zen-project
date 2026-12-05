"""prod-index/1 (incident #4 fix, owner-approved 2026-11-30): which strings count as production-derived, and the send-time guard.

A string is production-derived only if
  (a) it occurs in a production record under ~/zen_private_prod (excluding keys/, the synthetic SYN-* test traces in
      repo_local/tests/fixtures/integrity, and caches), and
  (b) it occurs in NO git-tracked file of the repo (synthetic templates, datasets and configs live there).
Strings are JSON string leaves and text lines of >= MIN_CHARS characters. Each carries the number of production records it occurs
in (a jsonl line, a top-level list element or dict value of a json file, or a whole text file).

Send-time guard (privacy-guard/1): every model request is scanned at the provider choke point before it is sent. A request is
refused if it contains a production-derived string with more than GUARD_WORDS words OR one that occurs in fewer than GUARD_RECORDS
production records. The index lives in memory only; nothing from ~/zen_private_prod is written anywhere."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import threading
from pathlib import Path

VERSION = "prod-index/1"
GUARD_VERSION = "privacy-guard/2"
MIN_CHARS = 24
_WORD = re.compile(r"[^\W_]+(?:'[^\W_]+)?", re.U)       # same tokenizer as scripts/privacy_ngram_classify.py (allowlist ids)
GUARD_WORDS = 5
GUARD_RECORDS = 5
EXCLUDE_PARTS = {"keys", "__pycache__"}
EXCLUDE_PREFIXES = ("repo_local/tests/fixtures/integrity",)
# prod-index/1.1 (amendment 8): tracked copies of MODEL-GENERATED calls (gate KAT fixtures) are not synthetic templates; a string in them
# that also occurs in production stays production-derived, so committing a fixture never weakens the guard.
TRACKED_SKIP = ("tests/gate_kats/",)
REPO = Path(__file__).resolve().parents[3]
_lock = threading.Lock()
_IDX: "ProdIndex | None" = None


def _leaves(x, out: set) -> None:
    if isinstance(x, str):
        s = x.strip()
        if len(s) >= MIN_CHARS: out.add(s)
        if "\n" in s:
            for ln in s.splitlines():
                ln = ln.strip()
                if len(ln) >= MIN_CHARS: out.add(ln)
    elif isinstance(x, dict):
        for v in x.values(): _leaves(v, out)
    elif isinstance(x, list):
        for v in x: _leaves(v, out)


def _records(f: Path):
    """yield one set of strings per production record."""
    try:
        txt = f.read_text(encoding="utf-8")
    except Exception:  # noqa: BLE001
        return
    if f.suffix == ".jsonl":
        for ln in txt.splitlines():
            if not ln.strip(): continue
            s: set = set()
            try: _leaves(json.loads(ln), s)
            except json.JSONDecodeError: _leaves(ln, s)
            yield s
    elif f.suffix == ".json":
        try: d = json.loads(txt)
        except json.JSONDecodeError:
            s = set(); _leaves(txt, s); yield s; return
        parts = d if isinstance(d, list) else list(d.values()) if isinstance(d, dict) else [d]
        for p in parts:
            s = set(); _leaves(p, s); yield s
    elif f.suffix in (".txt", ".md", ".csv", ".yaml", ".yml", ".tsv"):
        s = set(); _leaves(txt, s); yield s


def tracked_strings(repo: Path = REPO) -> set:
    out: set = set()
    try:
        files = subprocess.run(["git", "ls-files"], cwd=repo, capture_output=True, text=True, timeout=60).stdout.split("\n")
    except Exception:  # noqa: BLE001
        files = []
    for rel in files:
        p = repo / rel
        if not rel or rel.startswith(TRACKED_SKIP) or not p.is_file() or p.stat().st_size > 50_000_000: continue
        try: txt = p.read_text(encoding="utf-8")
        except Exception: continue  # noqa: E701
        _leaves(txt, out)
        if p.suffix in (".json", ".jsonl"):
            for ln in (txt.splitlines() if p.suffix == ".jsonl" else [txt]):
                try: _leaves(json.loads(ln), out)
                except Exception: pass  # noqa: E701
    return out


class ProdIndex:
    def __init__(self, root: Path | None = None, repo: Path | None = None):
        self.root = Path(root or os.environ.get("ZEN_PRIVATE_PROD_DIR") or Path.home() / "zen_private_prod")
        counts: dict[str, int] = {}; files = 0
        if self.root.exists():
            for f in sorted(self.root.rglob("*")):
                rel = f.relative_to(self.root).as_posix()
                if not f.is_file() or set(f.relative_to(self.root).parts) & EXCLUDE_PARTS or rel.startswith(EXCLUDE_PREFIXES): continue
                if f.stat().st_size > 60_000_000: continue
                files += 1
                for s in _records(f):
                    for x in s: counts[x] = counts.get(x, 0) + 1
        tracked = tracked_strings(Path(repo or REPO))
        self.dropped_tracked = sum(1 for x in counts if x in tracked)
        self.counts = {x: n for x, n in counts.items() if x not in tracked}
        self.files = files
        self.by_prefix: dict[str, list[str]] = {}
        for x in self.counts: self.by_prefix.setdefault(x[:MIN_CHARS], []).append(x)

    def find(self, text: str) -> list[str]:
        """production-derived strings occurring in text (substring scan via a MIN_CHARS-prefix index)."""
        t = text or ""; hits = []
        if len(t) < MIN_CHARS or not self.by_prefix: return hits
        bp = self.by_prefix
        for i in range(len(t) - MIN_CHARS + 1):
            c = bp.get(t[i:i + MIN_CHARS])
            if c:
                for x in c:
                    if t.startswith(x, i): hits.append(x)
        return hits

    def reason(self, s: str) -> str | None:
        if s.strip() in self.counts: return "production-derived text (prod-index/1: in a production record, in no tracked repo file)"
        if self.find(s): return "contains production-derived text (prod-index/1)"
        return None

    def allowed(self, x: str) -> bool:
        """owner-reviewed allowlist (incident 4, 2026-12-05): ~/zen_private_prod/privacy_review/ALLOWLIST.json; only entries with status 'approved' count (proposed/rejected never do).
        An entry is the sha1[:12] of the string's word tokens; the match is exact, so it is the ONLY exception path and it is never widened by the guard itself."""
        if not hasattr(self, "_allow"):
            self._allow = set()
            try:
                f = Path(self.root) / "privacy_review" / "ALLOWLIST.json"; self._allow = {e["id"] for e in json.loads(f.read_text(encoding="utf-8")).get("entries", []) if e.get("status") == "approved"}
            except Exception: pass
        return bool(self._allow) and hashlib.sha1(" ".join(_WORD.findall(x)).encode()).hexdigest()[:12] in self._allow

    def guard_hits(self, text: str) -> list[dict]:
        out = []
        for x in sorted(set(self.find(text))):
            if self.allowed(x): continue
            w, n = len(x.split()), self.counts[x]
            if w > GUARD_WORDS or n < GUARD_RECORDS:
                out.append({"words": w, "production_records": n, "chars": len(x)})       # counts only; never the text
        return out

    def stats(self) -> dict:
        return {"version": VERSION, "files": self.files, "strings": len(self.counts), "dropped_as_tracked_in_repo": self.dropped_tracked}


def index() -> ProdIndex:
    global _IDX
    with _lock:
        if _IDX is None: _IDX = ProdIndex()
        return _IDX


def reset() -> None:
    global _IDX
    with _lock: _IDX = None


# stages that ship a FINISHED call (model-written text) to a judge: the whole payload is guarded (incident 4, owner 2026-12-05).
# Generation-time stages (caller/agent messages, audit, adjudicator) stay at privacy-guard/2 scope until the owner decides (amendment 7).
FULL_SCOPE_STAGES = {"filter1_judge", "filter1_factcheck", "screen_escape_factcheck", "replay_judge", "judge", "scorecard_judge", "item_judge", "multiturn_judge", "gate_fp_check"}


class PrivacyGuardRefusal(Exception):
    pass


def request_text(req) -> str:
    parts = [req.system or ""]
    for m in req.messages or []:
        parts.append(m.content if isinstance(m.content, str) else json.dumps(m.content, ensure_ascii=False, default=str))
        if getattr(m, "tool_calls", None): parts.append(json.dumps(m.tool_calls, ensure_ascii=False, default=str))
    if req.tools: parts.append(json.dumps(req.tools, ensure_ascii=False, default=str))
    return "\n".join(parts)


def injected_text(req) -> str:
    """privacy-guard/2 scope: what WE inject (system prompt, guidance, records on screen, tool schemas). Messages carry the call
    as the models wrote it during the run (turns, STT, sandbox results) and are logged, not blocked (amendment 7, owner 2026-11-30)."""
    parts = [req.system or ""]
    if req.tools: parts.append(json.dumps(req.tools, ensure_ascii=False, default=str))
    return "\n".join(parts)


def check_request(req) -> list[dict]:
    """privacy-guard/2: [] when the request may be sent; otherwise the offending strings' counts (no text). Only injected material
    is checked; ZEN_PRIVACY_GUARD_SCOPE=all restores privacy-guard/1 (every message too)."""
    if os.environ.get("ZEN_PRIVACY_GUARD", "1") == "0":
        return []
    full = os.environ.get("ZEN_PRIVACY_GUARD_SCOPE") == "all" or getattr(req, "stage", None) in FULL_SCOPE_STAGES
    return index().guard_hits(request_text(req) if full else injected_text(req))


def note_request(req) -> list[dict]:
    """counts of guard-level production phrases inside model-written call content (logged as privacy_note; never blocks)."""
    return index().guard_hits(request_text(req))


def enforce_route(route: str, system: str = "", user: str = "", tools=None, log: Path | None = None) -> None:
    """privacy-guard/3 for every outbound route that does not go through Client.complete (raw-REST judges, shadow auditor, canaries).
    Blocking. Scope = the WHOLE payload (system + user + tools): these routes send model-written call text, and nothing production-derived may leave.
    Raises PrivacyGuardRefusal with counts only (never the text). ZEN_PRIVACY_GUARD=0 is not honoured here."""
    text = "\n".join([system or "", user or "", json.dumps(tools, ensure_ascii=False, default=str) if tools else ""])
    hits = index().guard_hits(text)
    if hits:
        if log is not None:
            try:
                with open(log, "a") as fh: fh.write(json.dumps({"route": route, "decision": "refused", "hits": hits}) + "\n")
            except Exception: pass
        raise PrivacyGuardRefusal(f"privacy guard ({route}): payload contains {len(hits)} production-derived string(s); refused before sending")
