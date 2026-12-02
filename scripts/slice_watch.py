"""Status page for the vertical-slice authoring run (₹0, read-only): spend, projection, per-layer progress, items and reviewer reasons.

Shows only our own authored metadata and run counts; no production text. Usage:
  slice_watch.py --run ~/zen_experiments/m-meta-slice --serve 8788     (loopback only, rebuilt on every request, page refreshes itself)
  slice_watch.py --run ... --out page.html                             (snapshot for publishing)
"""
from __future__ import annotations

import argparse
import html
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
import slice_author as S  # noqa: E402

E = lambda x: html.escape(str(x if x is not None else ""))
CSS = ("body{font:14px/1.45 system-ui,sans-serif;margin:0;padding:16px;background:#fff;color:#111;overflow-wrap:anywhere}"
       "@media(prefers-color-scheme:dark){:root:not([data-theme=light]) body{background:#161615;color:#eee}}:root[data-theme=dark] body{background:#161615;color:#eee}"
       "h1{font-size:20px}h2{font-size:15px;margin:20px 0 6px}.w{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px}"
       "td,th{border-bottom:1px solid #8884;padding:4px 6px;text-align:left;vertical-align:top}.bad{color:#b3261e}.ok{color:#1f7a4d}b.big{font-size:20px}")


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def render(run: Path, cap: float = 6.0, refresh: int = 0) -> str:
    counts = {"domain": 1, "use_cases": 1, "tools": len(S.TOOLS), "scenarios": len(S.SCENARIOS), "situation_templates": len(S.SCENARIOS),
              "unobserved_transitions": 1, "deployments": 1, "prompts": 2, "locale_phrasing": len(S.LOCALES)}
    spent = S.spent(run) + S.sourcing_spent(run)
    status = json.loads((run / "slice_status.json").read_text()) if (run / "slice_status.json").exists() else {}
    layers, items, last = [], [], None
    done_total = 0
    for layer in S.ORDER:
        recs = _jsonl(run / layer / "authoring.jsonl"); rows = S.latest(run, layer); done_total += len(rows)
        att = [r for r in recs if r["role"] == "author"]; rej = [r for r in recs if r.get("verdict") == "reject"]
        led = _jsonl(run / layer / "api_ledger.jsonl")
        st = status.get(layer); state = "done" if st == "done" else "STOPPED" if st else "running" if recs else "waiting"
        layers.append(f"<tr><td>{E(layer)}</td><td>{state}</td><td>{len(rows)} / {counts[layer]}</td><td>{len(att)}</td><td>{len(rej)}</td>"
                      f"<td>${sum(float(r.get('cost_usd') or 0) for r in led):.3f}</td></tr>")
        for key, r in sorted(rows.items()):
            item = r["item"]; s = S.status_of(item)
            why = [x for rec in recs if rec.get("item_id") == r["registry_item"] and rec.get("verdict") in ("reject", "needs_source") for x in rec.get("reasons", [])]
            cls = "ok" if s in ("reviewed", "mock") else "bad"
            items.append(f"<tr><td>{E(layer)}</td><td>{E(S.key_of(layer, item, 0))}</td><td class={cls}>{E(s)}</td><td>{E(' · '.join(why)[:600])}</td></tr>")
        if recs: last = recs[-1]
    total = S.total_items()
    proj = S.project(run, spent, done_total)                    # discarded attempts are sunk cost, not part of the per-item average
    stop = status.get("stopped")
    now = time.strftime("%H:%M:%S UTC", time.gmtime())
    return (f"<!doctype html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            + (f"<meta http-equiv=refresh content={refresh}>" if refresh else "") + f"<title>Slice Authoring</title><style>{CSS}</style></head><body>"
            f"<h1>Vertical slice authoring</h1><p>Updated {now}. Items <b class=big>{done_total} / {total}</b> · spent <b class=big>${spent:.3f}</b> of ${cap:.2f}"
            f" · projected ${proj:.2f}</p>"
            + (f"<p class=bad><b>Run stopped:</b> {E(json.dumps(stop, default=str)[:500])}</p>" if stop else "")
            + (f"<p>Last request: {E(last.get('id'))} ({E(last.get('role'))}, {E(last.get('layer'))})</p>" if last else "<p>No request sent yet.</p>")
            + "<h2>Layers</h2><div class=w><table><tr><th>layer</th><th>state</th><th>items</th><th>author attempts</th><th>rejections</th><th>cost</th></tr>" + "".join(layers)
            + "</table></div><h2>Items</h2><div class=w><table><tr><th>layer</th><th>item</th><th>review</th><th>reviewer reasons</th></tr>" + "".join(items)
            + "</table></div><p>Nothing here is approved or reviewed by a native speaker. Review verdicts are model verdicts.</p></body></html>")


def serve(run: Path, port: int, cap: float) -> None:
    class H(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            try: body = render(run, cap, refresh=5).encode()
            except Exception as e:  # noqa: BLE001  a half-written line must not kill the viewer
                body = f"<meta http-equiv=refresh content=5>reading the run: {E(type(e).__name__)}".encode()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--serve", type=int); ap.add_argument("--out"); ap.add_argument("--cap-usd", type=float, default=6.0)
    a = ap.parse_args(); run = Path(a.run).expanduser()
    if a.out: Path(a.out).write_text(render(run, a.cap_usd))
    if a.serve: serve(run, a.serve, a.cap_usd)


if __name__ == "__main__":
    main()
