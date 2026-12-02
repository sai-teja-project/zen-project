"""live-view/1 web viewer: FastAPI + server-sent events, loopback only, no CDN (the page is one local file).
Also writes a self-contained snapshot (zen view --snapshot)."""
from __future__ import annotations

import asyncio
import ipaddress
import json
import threading
import time
from pathlib import Path

from zen.live import fonts

STATIC = Path(__file__).parent / "static" / "viewer.html"   # fonts inlined at serve/snapshot time (owner fix 7)


def check_loopback(host: str) -> None:
    if host == "localhost":
        return
    try:
        ok = ipaddress.ip_address(host).is_loopback
    except ValueError:
        ok = False
    if not ok:
        raise SystemExit(f"live-view: refusing to bind {host!r}; the viewer binds to loopback only (use an SSH tunnel)")


_diag_lock = threading.Lock()
_diag_cache: dict = {}


def diagnostics(run: Path, rebuild: bool = False) -> dict | None:
    """the run's diagnostic bundle, rebuilt only when its inputs changed; single-flight (one build at a time per process, other
    callers get the last bundle meanwhile), so concurrent viewers never stack rebuilds."""
    run = Path(run).expanduser(); f = run / "live" / "diagnostic_bundle.json"
    if not (run / "calls").exists():
        return None
    srcs = list((run / "calls").glob("*.json")) + [run / "live" / "events.jsonl"]
    newest = max([p.stat().st_mtime for p in srcs if p.exists()] or [0])
    key = str(run); hit = _diag_cache.get(key)
    if hit and hit[0] >= newest and not rebuild:
        return hit[1]
    if not rebuild and f.exists() and f.stat().st_mtime >= newest:
        b = json.loads(f.read_text(encoding="utf-8")); _diag_cache[key] = (newest, b); return b
    if not _diag_lock.acquire(blocking=hit is None):
        return hit[1] if hit else None                       # a build is running: serve the previous bundle
    try:
        from zen.live.diagnostics import build
        b = build(run); _diag_cache[key] = (newest, b); return b
    finally:
        _diag_lock.release()


def snapshot_split(run: str | Path, out_dir: str | Path) -> dict:
    """the published form: index.html (the viewer, no data inline) + events.json + diagnostic_bundle.json beside it."""
    from zen.live.events import dehome, mask_endpoints, read, redact
    run = Path(run).expanduser(); out_dir = Path(out_dir).expanduser(); out_dir.mkdir(parents=True, exist_ok=True)
    ev = read(run)
    if not ev:
        from zen.live.replay import convert
        convert(run); ev = read(run)
    d = diagnostics(run, rebuild=True)
    (out_dir / "events.json").write_text("[\n" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in mask_endpoints(dehome(redact(ev)))) + "\n]\n", encoding="utf-8")
    (out_dir / "diagnostic_bundle.json").write_text(json.dumps(mask_endpoints(dehome(d)), ensure_ascii=False, default=str), encoding="utf-8")
    meta = {"run": run.name, "created": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "events_file": "events.json",
            "diagnostics_files": ["diagnostic_bundle.json"], "bundle_file": "diagnostic_bundle.json"}
    html = fonts.inject(STATIC.read_text(encoding="utf-8")).replace("<script>\n\"use strict\";", f"<script>window.ZEN_SNAPSHOT={json.dumps(meta)};</script>\n<script>\n\"use strict\";", 1)
    (out_dir / "index.html").write_text(html, encoding="utf-8")
    return {"dir": str(out_dir), "files": {p.name: p.stat().st_size for p in out_dir.iterdir()}}


def snapshot(run: str | Path, out: str | Path, compare: list | None = None, bundle_file: str | None = None) -> Path:
    """The same viewer as one self-contained HTML file with the events embedded (no network at all)."""
    from zen.live.events import read, redact
    run = Path(run).expanduser(); ev = read(run)
    if not ev:
        from zen.live.replay import convert
        convert(run); ev = read(run)
    diags = [d for d in [diagnostics(run)] + [diagnostics(Path(x)) for x in compare or []] if d]
    data = {"run": run.name, "created": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "events": redact(ev), "diagnostics": diags, "bundle_file": bundle_file}
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--")
    html = fonts.inject(STATIC.read_text(encoding="utf-8")).replace("<script>\n\"use strict\";", f"<script>window.ZEN_SNAPSHOT={blob};</script>\n<script>\n\"use strict\";", 1)
    assert "window.ZEN_SNAPSHOT=" in html
    out = Path(out).expanduser(); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(html, encoding="utf-8")
    return out


try:                                  # module scope: FastAPI resolves the (postponed) annotation from module globals
    from starlette.requests import Request as _Request
except ImportError:  # pragma: no cover  (viewer extra not installed)
    _Request = None  # type: ignore[assignment]
STREAMS = {"active": 0, "opened": 0}
HEARTBEAT_S = 10.0
STREAM_MAX_S = 600.0           # a stream closes after 10 min; EventSource reconnects with Last-Event-ID and resumes


def _read_from(f: Path, pos: int, line_no: int) -> tuple[list[tuple[int, str]], int, int]:
    out = []
    if not f.exists():
        return out, pos, line_no
    with open(f, encoding="utf-8") as h:
        h.seek(pos)
        while True:
            ln = h.readline()
            if not ln or not ln.endswith("\n"):
                break
            pos = h.tell(); line_no += 1; out.append((line_no, ln.strip()))
    return out, pos, line_no


def make_app(run: str | Path, compare: list | None = None):
    from fastapi import FastAPI
    from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
    from starlette.concurrency import run_in_threadpool
    run = Path(run).expanduser(); f = run / "live" / "events.jsonl"
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/", response_class=HTMLResponse)
    def index():
        return fonts.inject(STATIC.read_text(encoding="utf-8"))

    @app.get("/api/diagnostics")
    def diag():
        return JSONResponse({"runs": [d for d in [diagnostics(run)] + [diagnostics(Path(x)) for x in compare or []] if d]})

    @app.get("/api/events")
    def events():
        from zen.live.events import read
        return JSONResponse(read(run))

    @app.get("/watch", response_class=HTMLResponse)
    def watch():
        from zen.live.watch_page import render
        return HTMLResponse(render(run), headers={"Cache-Control": "no-store"})

    @app.get("/healthz")
    def healthz():
        return {"ok": True, "run": run.name, "events_file": f.exists(), "streams_active": STREAMS["active"], "streams_opened": STREAMS["opened"]}

    @app.get("/stream")
    async def stream(request: "_Request", start: int = 0):
        """live tail of events.jsonl after line `start` (or after the Last-Event-ID a reconnecting EventSource sends). Each event
        carries its line number as the SSE id. Heartbeat every HEARTBEAT_S; closes on client disconnect or after STREAM_MAX_S.
        File reads run in a worker thread, so no stream ever blocks the event loop or other clients."""
        try:
            start = max(start, int(request.headers.get("last-event-id") or 0))
        except ValueError:
            pass

        async def gen():
            STREAMS["active"] += 1; STREAMS["opened"] += 1
            pos, line_no = 0, 0; t0 = last_beat = time.monotonic()
            try:
                yield "retry: 2000\n\n"
                while True:
                    if await request.is_disconnected():
                        break
                    rows, pos, line_no = await run_in_threadpool(_read_from, f, pos, line_no)
                    for n, ln in rows:
                        if n > start:
                            yield f"id: {n}\ndata: {ln}\n\n"
                    now = time.monotonic()
                    if now - last_beat >= HEARTBEAT_S:
                        yield ": heartbeat\n\n"; last_beat = now
                    if now - t0 >= STREAM_MAX_S:
                        break
                    await asyncio.sleep(0.5)
            finally:
                STREAMS["active"] -= 1
        return StreamingResponse(gen(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no", "Connection": "keep-alive"})
    return app


def serve(run: str | Path, host: str = "127.0.0.1", port: int = 8787, compare: list | None = None) -> None:
    check_loopback(host)
    import uvicorn
    uvicorn.run(make_app(run, compare), host=host, port=port, log_level="warning", timeout_keep_alive=5, limit_concurrency=200,
                timeout_graceful_shutdown=3)
