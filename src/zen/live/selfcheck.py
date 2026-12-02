"""live-view/2 multi-client self-check (loopback only): N concurrent live streams (browser tabs), while /healthz, / and /api/events
must answer within 2 s; one appended event must reach every stream; streams must close when the clients go.
python -m zen.live.selfcheck <run_dir> [--tabs 3] [--url http://127.0.0.1:8787]   (without --url it starts its own server)"""
from __future__ import annotations

import json
import socket
import sys
import threading
import time
from pathlib import Path


def run_check(run: Path, tabs: int = 3, url: str | None = None, append: bool = True) -> dict:
    import httpx
    from zen.live.server import check_loopback
    srv = th = None
    if url is None:
        import uvicorn
        from zen.live.server import make_app
        s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
        srv = uvicorn.Server(uvicorn.Config(make_app(run), host="127.0.0.1", port=port, log_level="error", timeout_keep_alive=5))
        th = threading.Thread(target=srv.run, daemon=True); th.start(); url = f"http://127.0.0.1:{port}"
    check_loopback(url.split("//")[1].split(":")[0])
    for _ in range(100):
        try: httpx.get(url + "/healthz", timeout=1); break
        except Exception: time.sleep(0.05)  # noqa: E701
    f = Path(run).expanduser() / "live/events.jsonl"; n0 = len(f.read_text().splitlines()) if f.exists() else 0
    got = {i: [] for i in range(tabs)}; opened = threading.Barrier(tabs + 1, timeout=10)

    def tab(i):
        with httpx.Client(timeout=httpx.Timeout(5, read=30)) as c:
            with c.stream("GET", f"{url}/stream?start={n0}") as r:
                first = True
                for line in r.iter_lines():
                    if first: first = False; opened.wait()          # noqa: E702  stream is open
                    if line.startswith("data: "):
                        got[i].append(json.loads(line[6:])); break
    ts = [threading.Thread(target=tab, args=(i,), daemon=True) for i in range(tabs)]
    for t in ts: t.start()
    opened.wait()
    t0 = time.monotonic(); h = httpx.get(url + "/healthz", timeout=2).json()
    page = httpx.get(url + "/", timeout=2).status_code; evs = httpx.get(url + "/api/events", timeout=5).status_code
    answer_s = round(time.monotonic() - t0, 3)
    if append:
        with open(f, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ts": time.time(), "call_id": None, "turn": None, "role": "engine", "profile": None, "type": "selfcheck",
                                 "payload": {"note": "viewer multi-client self-check"}}) + "\n")
    for t in ts: t.join(timeout=15)
    for _ in range(60):
        if httpx.get(url + "/healthz", timeout=2).json().get("streams_active", 0) <= h.get("streams_active", 0) - tabs: break
        time.sleep(0.1)
    after = httpx.get(url + "/healthz", timeout=2).json()
    res = {"tabs": tabs, "streams_active_while_open": h.get("streams_active"), "healthz_ok": h.get("ok"), "page": page, "api_events": evs,
           "answer_s": answer_s, "event_reached_tabs": sum(1 for i in range(tabs) if got[i]), "streams_active_after": after.get("streams_active")}
    res["ok"] = bool(res["healthz_ok"] and page == 200 and evs == 200 and answer_s < 2 and res["streams_active_while_open"] >= tabs
                     and (res["event_reached_tabs"] == tabs or not append) and res["streams_active_after"] <= res["streams_active_while_open"] - tabs)
    if srv: srv.should_exit = True; th.join(timeout=5)
    return res


if __name__ == "__main__":
    a = sys.argv[1:]; run = Path(a[0]).expanduser()
    tabs = int(a[a.index("--tabs") + 1]) if "--tabs" in a else 3
    url = a[a.index("--url") + 1] if "--url" in a else None
    r = run_check(run, tabs, url, append="--no-append" not in a); print(json.dumps(r)); sys.exit(0 if r["ok"] else 1)
