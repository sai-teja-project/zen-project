"""source-facts/1 (amendment A6): fill sourced-fact CANDIDATES from official or reputable web sources. No LLM, no paid API.

For each request in registries/meta/fact_requests.yaml:
  1. search (DuckDuckGo HTML endpoint, no key) restricted to official domains first (gov.in, pib.gov.in, cbic.gov.in, irdai.gov.in, morth.nic.in),
     unless the request lists sources itself;
  2. fetch each candidate page (HTTP only), strip tags, hash the text;
  3. value_found_in_source = every keyword of the request occurs in the page text (case-insensitive);
  4. write a SourcedFact with status "candidate" (source URL/title, as_of = fetch date or the request's as_of_claim, recheck_by = +90 days,
     evidence {fetched_at, sha256, value_found_in_source, keywords_found, chars}).
Candidates go to registries/meta/sourced_facts_candidates.jsonl. Only the OWNER moves a fact to registries/meta/sourced_facts.jsonl with
status approved and an approval record. Cost: $0 (HTTP only); requests/bytes are counted and reported.

Usage: source_facts.py [--max-results 3] [--offline-html FILE]   (offline: test the extraction on a saved page)
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.meta.schemas import SourcedFact  # noqa: E402

OFFICIAL = ["pib.gov.in", "cbic-gst.gov.in", "cbic.gov.in", "gst.gov.in", "irdai.gov.in", "morth.nic.in", "egazette.gov.in"]
UA = "Mozilla/5.0 (compatible; zen-source-facts/1)"
STATS = {"requests": 0, "bytes": 0}


def _get(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        b = r.read(3_000_000); STATS["requests"] += 1; STATS["bytes"] += len(b)
        return b.decode("utf-8", errors="replace")


def page_text(raw: str) -> tuple[str, str]:
    t = re.search(r"<title[^>]*>(.*?)</title>", raw, re.S | re.I)
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
    body = html.unescape(re.sub(r"<[^>]+>", " ", body))
    return (html.unescape(t.group(1)).strip() if t else ""), re.sub(r"\s+", " ", body)


def search(query: str, n: int) -> list[str]:
    raw = _get("https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query))
    urls = []
    for m in re.finditer(r'class="result__a"[^>]*href="([^"]+)"', raw):
        u = html.unescape(m.group(1))
        q = urllib.parse.parse_qs(urllib.parse.urlparse(u).query).get("uddg")
        u = q[0] if q else u
        if u.startswith("http") and u not in urls: urls.append(u)
        if len(urls) >= n: break
    return urls


def candidate(req: dict, url: str, title: str, text: str, now: dt.date) -> SourcedFact:
    found = [k for k in req["keywords"] if k.lower() in text.lower()]
    return SourcedFact(id=req["id"], key=req["key"], value=req["value"], unit=req.get("unit", ""), scope=req.get("scope", {}), source_url=url,
                       source_title=title[:200] or url, as_of=req.get("as_of_claim") or now.isoformat(), recheck_by=(now + dt.timedelta(days=90)).isoformat(),
                       evidence={"fetched_at": now.isoformat(), "sha256": hashlib.sha256(text.encode()).hexdigest()[:16],
                                 "value_found_in_source": len(found) == len(req["keywords"]), "keywords_found": found, "chars": len(text)},
                       status="candidate")


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--max-results", type=int, default=3); ap.add_argument("--offline-html"); a = ap.parse_args()
    reqs = yaml.safe_load((REPO / "registries/meta/fact_requests.yaml").read_text())["requests"]; now = dt.date.today(); out = []
    for r in reqs:
        urls = list(r.get("sources") or [])
        if a.offline_html:
            title, text = page_text(Path(a.offline_html).read_text()); out.append(candidate(r, "file://" + a.offline_html, title, text, now)); continue
        if not urls:
            q = f'{r["key"].replace("_", " ")} {" ".join(r["keywords"])} ' + " OR ".join(f"site:{d}" for d in OFFICIAL)
            try: urls = search(q, a.max_results)
            except Exception as e: print(r["id"], "search failed:", type(e).__name__); urls = []
        best = None
        for u in urls:
            try: title, text = page_text(_get(u))
            except Exception as e: print(r["id"], "fetch failed:", u[:80], type(e).__name__); continue
            c = candidate(r, u, title, text, now)
            if best is None or len(c.evidence["keywords_found"]) > len(best.evidence["keywords_found"]): best = c
            if c.evidence["value_found_in_source"]: break
        if best: out.append(best)
        print(f'{r["id"]:28s} {"FOUND" if best and best.evidence["value_found_in_source"] else "not found"} '
              f'{(best.source_url[:70] if best else "-")}')
    p = REPO / "registries/meta/sourced_facts_candidates.jsonl"
    p.write_text("".join(json.dumps(c.model_dump(), ensure_ascii=False) + "\n" for c in out))
    print(json.dumps({"candidates": len(out), "value_found": sum(c.evidence["value_found_in_source"] for c in out), "http_requests": STATS["requests"],
                      "bytes": STATS["bytes"], "cost_usd": 0.0}))


if __name__ == "__main__":
    main()
