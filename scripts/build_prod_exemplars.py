"""Build engine-ready exemplar resources from PRIVATE production windows (2026-11-20). CONDITIONING agents only; the
held-out VALIDATION agents are never written into a generation resource. Output files are private (mode 600) and are
referenced by path (ZEN_CUSTOMER_EXEMPLARS / ZEN_AGENT_EXEMPLARS); nothing here enters the repo or a benchmark artifact.
Windows only (2 lines), never trajectories. Selection is stratified by communicative purpose and phase, not by length.
Usage: python scripts/build_prod_exemplars.py <private_resources_dir>"""
import json, os, random, sys
from pathlib import Path

d = Path(sys.argv[1]); rng = random.Random(7)
import re
_PII = [(re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"), "<email>"), (re.compile(r"(?:\+?91[\s-]?)?\b\d[\d\s-]{8,}\d\b"), "<number>"),
        (re.compile(r"\b[A-Z]{2}\s?\d{1,2}\s?[A-Z]{1,3}\s?\d{3,4}\b"), "<vehicle-no>"), (re.compile(r"\d{6,}"), "<number>")]


def scrub(t):
    """Deterministic scrub of contact numbers, long digit strings, emails and vehicle registrations. Personal NAMES are
    NOT reliably removable; windows are short, but sending them to a model provider still needs explicit approval."""
    for rx, rep in _PII:
        t = rx.sub(rep, t or "")
    return t
cb = [json.loads(l) for l in (d / "customer_behaviour.jsonl").read_text().splitlines() if l.strip()]
ae = [json.loads(l) for l in (d / "agent_exemplar.jsonl").read_text().splitlines() if l.strip()]
fr = [json.loads(l) for l in (d / "failure_recovery.jsonl").read_text().splitlines() if l.strip()]
assert all(x["split"] in ("conditioning", "validation") for x in cb + ae + fr)


def windows_c(rows):
    return [{"family": "PROD-" + r["agent_id"][-6:], "source": "prod:" + r["agent_id"][-6:], "phase": r["phase"], "purpose": r["purpose"],
             "lines": [["agent", scrub(r["agent_said"])], ["caller", scrub(r["customer"])]]} for r in rows if r["split"] == "conditioning" and r["agent_said"]]


def windows_a(rows):
    return [{"family": "PROD-" + r["agent_id"][-6:], "source": "prod:" + r["agent_id"][-6:], "phase": r["phase"], "purpose": r["purpose"],
             "lines": [["caller", scrub(r["customer_before"])], ["agent", scrub(r["agent_text"])], ["caller", scrub(r["customer_after"])]]}
            for r in rows if r["split"] == "conditioning"]


def windows_r(rows):
    return [{"family": "PROD-" + r["agent_id"][-6:], "source": "prod:" + r["agent_id"][-6:], "phase": r["phase"], "purpose": "repair",
             "lines": [["caller", scrub(r["trouble"])], ["agent", scrub(r["agent_response"])], ["caller", scrub(r["customer_after"] or "")]]}
            for r in rows if r["split"] == "conditioning" and r["recovered"]]


for name, w in (("customer", windows_c(cb)), ("agent", windows_a(ae) + windows_r(fr))):
    rng.shuffle(w)
    res = {"version": "interaction-exemplars/prod-1", "role": name,
           "provenance_label": "short excerpts from real phone calls (other businesses), shown for rhythm only",
           "provenance": "production call_dispositions; STT-recognised customer text; conditioning agents only",
           "validation_agents_excluded": True, "windows": w}
    p = d / f"exemplars_{name}_prod_v1.json"; p.write_text(json.dumps(res, ensure_ascii=False)); os.chmod(p, 0o600)
    print(name, len(w), "windows")
