"""Run the generation-methodology screening (experiments/<name>.yaml). 2026-11-19.

Gates (all must hold for a PAID run; --mock rehearses offline with mock profiles and skips only the approval gates):
  config approved: true; every situation status: approved and validates; sanitized colloquial resource approved;
  persistence.sync_command and verify_command configured and a probe round-trip succeeds.
Every attempt is saved as soon as it ends (including failures), with the exact config sha, code commit, situation sha,
all requests/payloads/responses, participant state, guidance records, runtime and director decisions, sandbox receipts
(final state + trace tool events) and validation; the manifest is rewritten and synced after each call. Nothing is
repaired or discarded.
Usage: python scripts/run_screening.py experiments/screening_v1.yaml [--mock]"""
import asyncio, datetime, hashlib, json, os, subprocess, sys
from dataclasses import asdict
from pathlib import Path

import yaml

cfg_path, mock = sys.argv[1], "--mock" in sys.argv
raw = Path(cfg_path).read_text(); cfg = yaml.safe_load(raw)
cfg_sha = hashlib.sha256(raw.encode()).hexdigest()
from zen.linguistics.guidance import resource_status
from zen.providers.base import make_client
from zen.simulation import engine as E
from zen.simulation.situation import load, situations_dir, validate

out = Path(cfg["persistence"]["local_dir"] + ("-mock" if mock else "")); out.mkdir(parents=True, exist_ok=True)
sits = {s: load(situations_dir() / f"{s}.yaml") for s in cfg["situations"]}
problems = {s: validate(x) for s, x in sits.items() if validate(x)}
gates = {"situations_valid": not problems}
if not mock:
    gates.update({"config_approved": bool(cfg.get("approved")),
                  "situations_approved": all(x.status == "approved" for x in sits.values()),
                  "sanitized_resource_approved": resource_status().get("why") == "approved",
                  "sync_configured": bool(cfg["persistence"].get("sync_command") and cfg["persistence"].get("verify_command"))})
    if gates["sync_configured"]:
        probe = out / "SYNC_PROBE.txt"; probe.write_text(cfg_sha)
        ok = subprocess.run(cfg["persistence"]["sync_command"].format(path=str(probe)), shell=True).returncode == 0 and \
             subprocess.run(cfg["persistence"]["verify_command"].format(path=str(probe)), shell=True).returncode == 0
        gates["sync_round_trip"] = ok
blocked = [k for k, v in gates.items() if not v]
if blocked:
    print(json.dumps({"refused": blocked, "situation_problems": problems}, indent=1)); sys.exit(2)
if mock:
    os.environ["ZEN_ALLOW_PENDING_SANITIZED"] = "1"
os.environ["ZEN_SIM_PARTIAL_DIR"] = str(out / "partials")      # per-turn partial evidence (survives blocks/crashes)
prof = {k: (f"mock-sim-{'customer' if k == 'customer' else 'agent' if k == 'agent' else 'director' if k == 'director' else 'author' if k == 'author' else 'realiser'}"
            if mock else v) for k, v in cfg["profiles"].items() if k != "semantic_review"}
ledger = out / "api_ledger.jsonl"
cl = lambda p: make_client(p, ledger_path=ledger, cache=False)
commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
MAN_PATH = out / "MANIFEST.json"
manifest = json.loads(MAN_PATH.read_text()) if ("--only" in sys.argv and MAN_PATH.exists()) else {"name": cfg["name"], "config_sha256": cfg_sha, "code_commit": commit, "mock": mock, "started": datetime.datetime.utcnow().isoformat() + "Z", "calls": []}


def sync(path):
    c = cfg["persistence"].get("sync_command")
    if c and not mock:
        subprocess.run(c.format(path=str(path)), shell=True, check=False)


async def review(s, rec):
    """Existing logic-review prompt (zen.orchestrator._logic). Preliminary model judgement, not human validation."""
    import types
    from zen import orchestrator as O
    from zen.schemas.trace import Trace
    from zen.simulation.privacy import PrivacyGuardClient, allowed_from
    from zen.simulation.situation import build, customer_view
    t = Trace.model_validate(rec.trace)
    c = types.SimpleNamespace(customer=customer_view(s), environment=s.channel, business={"legitimate_outcomes": s.legitimate_outcomes},
                              target_variants=[])
    stub = types.SimpleNamespace(exp=cfg["name"], batch=0, log=lambda step, **kw: None)
    rv = PrivacyGuardClient(cl(prof_review), allowed_from(build(s).initial_state) | set(s.synthetic_identifiers), rec.privacy_log, rec.payloads)
    out = await O._logic([t], {t.provenance.config_id: c}, rv, stub)
    return out.get(t.trace_id, {"note": "reviewer returned no verdict for this call"})


ONLY = tuple(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None   # (situation,method)
ATTEMPT_OFFSET = int(sys.argv[sys.argv.index("--attempt-offset") + 1]) if "--attempt-offset" in sys.argv else 0
prof_review = "mock-reviewer" if mock else cfg["profiles"]["semantic_review"]
prof_verifier = "mock-reviewer" if mock else cfg["profiles"].get("agent_view_verifier") or cfg["profiles"]["semantic_review"]


async def main():
    for sid in cfg["situations"]:
        s = sits[sid]
        for m in cfg["methods"]:
            if ONLY and (sid, m) != ONLY:
                continue
            for a in range(cfg.get("attempts_per_cell", 1)):
                a = a + ATTEMPT_OFFSET
                os.environ["ZEN_SIM_RUN_ID"] = f"{cfg['name']}|{sid}|{m}|a{a + 1}|{'mock' if mock else 'live'}"
                try:
                    if m == "A":
                        rec = await E.run_single_author(s, cl(prof["author"]))
                    else:
                        rec = await E.run_interactive(s, m, {"customer": cl(prof["customer"]), "agent": cl(prof["agent"]),
                                                            "director": cl(prof["director"]) if m == "C" else None,
                                                            "realiser": cl(prof["recognition_realiser"]),
                                                            # self-check/1 semantic verifier = the gate's agent-view verifier profile
                                                            "verifier": cl(prof_verifier)})
                except E.RealisationFailed as e:          # partial evidence kept
                    rec = e.rec
                except Exception as e:  # noqa: BLE001  kept as a failed attempt, never retried silently
                    rec = E.SimulationRecord(E.SIM_VERSION, m, sid, hashlib.sha256(s.model_dump_json().encode()).hexdigest(),
                                             status="failed", notes=[f"{type(e).__name__}: {e}"[:500]])
                rec.notes.append(f"config_sha256 {cfg_sha}; code_commit {commit}; attempt {a + 1}")
                if rec.trace:                                   # independent semantic validity review (Gemini), via the privacy gate
                    try:
                        rec.validation["semantic_review"] = await review(s, rec)
                    except Exception as e:  # noqa: BLE001
                        rec.validation["semantic_review"] = {"error": f"{type(e).__name__}: {e}"[:300]}
                f = out / f"{sid}__{m}__a{a + 1}.json"
                f.write_text(json.dumps(asdict(rec), ensure_ascii=False, indent=1, default=str))
                sr = (rec.validation or {}).get("semantic_review") or {}
                auto_ok = rec.status == "realised" and not (rec.validation or {}).get("errors") and sr.get("overall") in ("natural", "minor_issues")
                manifest["calls"].append({"file": f.name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "situation": sid,
                                          "method": m, "attempt": a + 1, "status": rec.status, "validation": rec.validation,
                                          "ended_by": rec.ended_by,
                                          "automated_acceptance": {"accepted": auto_ok, "rule": "realised AND no validator errors AND semantic review natural|minor_issues",
                                                                   "note": "automated + model review only; not human validation"}})
                (out / "MANIFEST.json").write_text(json.dumps(manifest, indent=1))
                sync(f); sync(out / "MANIFEST.json")
                print(sid, m, rec.status, rec.ended_by, rec.validation.get("errors"))

asyncio.run(main())
from zen.simulation.review import export
recs = [json.loads((out / c["file"]).read_text()) for c in manifest["calls"] if c["status"] != "failed"]
print(export(recs, {k: v.model_dump() for k, v in sits.items()}, out / "blind_review"))
