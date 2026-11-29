"""Bounded autonomous situation-synthesis demo (POC). Paid, small: 2 situations x 4 archetypes, Sonnet, privacy gate.
Optionally realises N valid synthesized situations with method B as a feasibility check (not part of the comparison).
Usage: python scripts/synthesis_demo.py <out_dir> [--realise N]"""
import asyncio, json, sys
from pathlib import Path
from zen.providers.base import make_client
from zen.simulation import engine as E
from zen.simulation.privacy import PrivacyGuardClient
from zen.simulation.situation import Situation
from zen.simulation.synthesis import diversity, synthesize

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
n_real = int(sys.argv[sys.argv.index("--realise") + 1]) if "--realise" in sys.argv else 0
ARCH = ["AUT-ARCH-SALES-EMI", "AUT-ARCH-RESCHEDULE", "AUT-ARCH-BOOKING-CANCEL", "AUT-ARCH-BILL-DISPUTE"]
led = out / "api_ledger.jsonl"


async def main():
    log = []
    cl = PrivacyGuardClient(make_client("litellm-sonnet", ledger_path=led, cache=False), set(), log)
    res = []
    for a in ARCH:
        res += await synthesize(a, "hi-IN", 2, cl, seed=7)
    (out / "synthesized.json").write_text(json.dumps({"privacy_log": log, "situations": res}, ensure_ascii=False, indent=1))
    ok = [r["situation"] for r in res if r.get("situation") and not r["problems"]]
    rep = {"proposed": len(res), "valid": len(ok), "invalid": [{"archetype": r["archetype"], "problems": r["problems"]} for r in res if r["problems"]],
           "diversity_all_valid": diversity(ok)}
    for a in ARCH:
        rep[f"diversity_{a}"] = diversity([s for s in ok if s["archetype"] == a])
    (out / "SYNTHESIS_REPORT.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))
    for s in ok[:n_real]:
        try:
            rec = await E.run_interactive(Situation.model_validate(s), "B", {"customer": make_client("litellm-sonnet", ledger_path=led, cache=False),
                                                                          "agent": make_client("litellm-sonnet", ledger_path=led, cache=False),
                                                                          "realiser": make_client("litellm-sonnet", ledger_path=led, cache=False)})
        except E.RealisationFailed as e:
            rec = e.rec
        E.save(rec, out / "realised")
        print("realised", s["id"], rec.status, rec.ended_by, rec.validation.get("errors"))

asyncio.run(main())
