"""live-view/1 console: zen watch <run_dir>, a textual dashboard over the same live/events.jsonl."""
from __future__ import annotations

import json
from pathlib import Path


def run(run_dir: str | Path) -> None:
    make_app(run_dir).run()


def make_app(run_dir: str | Path):
    from textual.app import App, ComposeResult
    from textual.containers import Horizontal, Vertical
    from textual.widgets import DataTable, Footer, Header, RichLog, Static
    f = Path(run_dir).expanduser() / "live" / "events.jsonl"

    class Watch(App):
        CSS = "#left{width:34} #stream{height:2fr} #side{height:1fr}"
        BINDINGS = [("q", "quit", "quit")]

        def compose(self) -> ComposeResult:
            yield Header(show_clock=True)
            with Horizontal():
                with Vertical(id="left"):
                    yield DataTable(id="calls"); yield Static(id="cost")
                with Vertical():
                    yield RichLog(id="stream", wrap=True, markup=False); yield RichLog(id="side", wrap=True, markup=False)
            yield Footer()

        def on_mount(self):
            self.pos = 0; self.st: dict = {}; self.usd = 0.0; self.complete = "completeness not checked yet"
            t = self.query_one("#calls", DataTable); t.add_columns("call", "status", "USD")
            self.title = f"zen watch {f.parent.parent.name}"; self.set_interval(0.5, self.tick)

        def tick(self):
            if not f.exists():
                return
            with open(f, encoding="utf-8") as h:
                h.seek(self.pos); lines = []
                while (ln := h.readline()) and ln.endswith("\n"):
                    lines.append(ln); self.pos = h.tell()
            s, g = self.query_one("#stream", RichLog), self.query_one("#side", RichLog)
            for ln in lines:
                try: e = json.loads(ln)
                except json.JSONDecodeError: continue  # noqa: E701
                c, p, ty = e.get("call_id") or "-", e.get("payload"), e.get("type")
                st = self.st.setdefault(c, {"status": "running", "usd": 0.0})
                p = p if isinstance(p, dict) else {}
                if ty == "caller_said": s.write(f"[{c} t{e.get('turn')}] CALLER: {p.get('text')}")
                elif ty == "stt_heard" and (p.get("planted") or p.get("differs")): s.write(f"[{c}]   STT heard{' (PLANTED)' if p.get('planted') else ''}: {p.get('text')}")
                elif ty == "agent_said": s.write(f"[{c} t{e.get('turn')}] AGENT: {p.get('text')}")
                elif ty == "tool_call": s.write(f"[{c}]   -> {p.get('name')}({json.dumps(p.get('arguments'), ensure_ascii=False)[:120]})")
                elif ty in ("tool_result", "tool_error"): s.write(f"[{c}]   <- {p.get('name')} {'ERROR' if ty == 'tool_error' else 'ok'}")
                elif ty == "gate_fail": g.write(f"[{c} t{e.get('turn')}] GATE FAIL {p.get('who')} #{p.get('attempt')}: {', '.join(p.get('gates') or {})}")
                elif ty == "retry": g.write(f"[{c} t{e.get('turn')}] retry {p.get('who')} #{p.get('attempt')}")
                elif ty == "audit": g.write(f"[{c}] AUDIT {p.get('auditor')}: {len(p.get('failures') or {})} finding groups")
                elif ty == "verdict": st["status"] = str(p.get("status")); g.write(f"[{c}] VERDICT {p.get('status')} ({p.get('when') or 'live'})")
                elif ty == "request":
                    u = float(((p.get("cost") or {}).get("usd")) or ((p.get("usage") or {}).get("cost_usd")) or 0); st["usd"] += u; self.usd += u
                    if p.get("error"): g.write(f"[{c}] REQUEST ERROR {e.get('profile')}: {(p['error'] or {}).get('message')}")
                elif ty == "exception": g.write(f"[{c}] EXCEPTION {p.get('where')}: {p.get('type')}: {p.get('message')}")
                elif ty == "governor" and p.get("decision") != "allowed": g.write(f"[{c}] GOVERNOR {p.get('decision')}: {p}")
                elif ty == "completeness":
                    self.complete = "COMPLETE" if p.get("ok") else "INCOMPLETE: " + ", ".join(x["name"] for x in p.get("checks") or [] if not x["ok"])
                    g.write(f"COMPLETENESS {self.complete}")
            t = self.query_one("#calls", DataTable); t.clear()
            for c, v in self.st.items():
                if c != "-": t.add_row(c, v["status"][:22], f"{v['usd']:.3f}")
            self.query_one("#cost", Static).update(f"running cost ${self.usd:.3f}\n{self.complete}")

    return Watch()
