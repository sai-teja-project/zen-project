"""Status page for the screening pool (₹0, read-only): every job's state, turns and spend. NO conversation text, so the page may be
shared by link. Usage: screen_watch.py --run <out> [--serve 8789 | --out page.html]"""
from __future__ import annotations

import argparse
import html
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "scripts"))
import screen_stage1 as S  # noqa: E402

E = lambda x: html.escape(str(x if x is not None else ""))
CSS = ("body{font:14px/1.45 system-ui,sans-serif;margin:0;padding:16px;background:#fff;color:#111;overflow-wrap:anywhere}"
       "@media(prefers-color-scheme:dark){:root:not([data-theme=light]) body{background:#161615;color:#eee}}:root[data-theme=dark] body{background:#161615;color:#eee}"
       "h1{font-size:20px}h2{font-size:15px;margin:20px 0 6px}.w{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px}"
       "td,th{border-bottom:1px solid #8884;padding:4px 6px;text-align:left;vertical-align:top}.bad{color:#b3261e}.ok{color:#1f7a4d}b.big{font-size:20px}")


def progress(d: Path) -> dict:
    turns = {"caller_said": 0, "agent_said": 0, "retry": 0}
    f = d / "live/events.jsonl"
    if f.exists():
        for l in f.read_text().splitlines():
            for k in turns:
                if f'"type": "{k}"' in l or f'"type":"{k}"' in l: turns[k] += 1
    return turns


def render(run: Path, refresh: int = 0) -> str:
    f = run / "pool_state.json"
    st = json.loads(f.read_text()) if f.exists() else {"jobs": [], "cap_usd": 12.0, "stopped": None}
    for extra in sorted(run.glob("*/pool_state.json")):                       # pools run inside this folder (the combo run)
        sub = json.loads(extra.read_text())
        for j in sub["jobs"]: j["dir"] = f"../{extra.parent.name}/jobs/{j['dir']}" if j.get("dir") else None
        st["jobs"] = st["jobs"] + sub["jobs"]
    spent = S.cost(run); checks = S.cost(run / "checks") if (run / "checks").exists() else 0.0
    counts: dict = {}
    rows, done = [], []
    for j in st["jobs"]:
        counts[j["status"]] = counts.get(j["status"], 0) + 1
        d = (run / "jobs" / j["dir"]).resolve() if j.get("dir") else None
        p = progress(d) if d else {"caller_said": 0, "agent_said": 0, "retry": 0}
        usd = S.cost(d) if d else 0.0
        res = j.get("result") or {}
        verdict = ("gate-clean" if res.get("spotless_candidate") else "failed: " + ", ".join(res.get("gates") or [])) if j["status"] == "completed" else (res.get("why") or "")
        cls = "ok" if res.get("spotless_candidate") else "bad" if j["status"] in ("completed", "infra", "engine_failed", "model_check_failed") else ""
        line = (f"<tr><td>{E(j['setting'])}</td><td>{E(j['plan']['plan_id'])} {E(j['plan']['language'])}</td><td>{E(j['status'])}{' (retry)' if j.get('attempt') else ''}</td>"
                f"<td>{p['caller_said']} / {p['agent_said']}</td><td>{p['retry']}</td><td>${usd:.3f}</td><td class='{cls}'>{E(str(verdict)[:140])}</td></tr>")
        (rows if j["status"] == "running" else done).append(line)
    head = "<tr><th>setting</th><th>plan</th><th>status</th><th>turns caller / agent</th><th>retries</th><th>cost</th><th>verdict</th></tr>"
    return (f"<!doctype html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            + (f"<meta http-equiv=refresh content={refresh}>" if refresh else "") + f"<title>Screening Pool</title><style>{CSS}</style></head><body>"
            f"<h1>Stage 1 screening</h1><p>Updated {time.strftime('%H:%M:%S UTC', time.gmtime())}. Spent <b class=big>${spent:.3f}</b> of ${st['cap_usd']:.2f} "
            f"(model checks ${checks:.3f}) · " + (E(", ".join(f"{v} {k}" for k, v in sorted(counts.items()))) or "no job started") + "</p>"
            + (f"<p class=bad><b>Stopped:</b> {E(json.dumps(st['stopped']))}</p>" if st.get("stopped") else "")
            + f"<h2>In flight</h2><div class=w><table>{head}{''.join(rows) or '<tr><td colspan=7>none</td></tr>'}</table></div>"
            f"<h2>Finished and waiting</h2><div class=w><table>{head}{''.join(done) or '<tr><td colspan=7>none</td></tr>'}</table></div>"
            "<p>Screening only: nothing is adopted. Gate-clean is not the final spotless verdict until adjudication and audit are recorded. No call text is shown.</p></body></html>")


def serve(run: Path, port: int) -> None:
    class H(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            try: body = render(run, refresh=5).encode()
            except Exception as e:  # noqa: BLE001
                body = f"<meta http-equiv=refresh content=5>reading the run: {E(type(e).__name__)}".encode()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--serve", type=int); ap.add_argument("--out"); a = ap.parse_args()
    run = Path(a.run).expanduser(); run.mkdir(parents=True, exist_ok=True)
    if a.out: Path(a.out).write_text(render(run))
    if a.serve: serve(run, a.serve)


if __name__ == "__main__":
    main()
