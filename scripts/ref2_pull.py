"""REF-2 stratified pull from the production Mongo (owner 2026-11-30). UNTESTED: this environment has no MONGODB_URI / jumphost tunnel.
Run where the production Mongo is reachable. Read-only: find() on call_dispositions with an indexed creation_date range; credentials ONLY
from the environment (MONGODB_URI); output ONLY to ~/zen_private_prod/ref2/pulled.jsonl (mode 600). Prints counts only.

Strata: agent (a proxy for deployment and scenario type) x month x direction (metadata.call_direction when present). Up to
--per-stratum calls per stratum, newest first. Language and domain are labelled afterwards in code (build_pool.py), and REF-2 caps each
language/domain slice at 200 calls.
Usage: MONGODB_URI=... ref2_pull.py --agents <file with one agent_id per line> --months 2026-09 2026-10 2026-11 [--per-stratum 40]"""
import argparse, collections, datetime, json, os
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument("--agents", required=True); ap.add_argument("--months", nargs="+", required=True)
ap.add_argument("--per-stratum", type=int, default=40); a = ap.parse_args()
from pymongo import MongoClient  # noqa: E402

db = MongoClient(os.environ["MONGODB_URI"], readPreference="secondaryPreferred")["test"]
OUT = Path.home() / "zen_private_prod/ref2"; OUT.mkdir(parents=True, exist_ok=True); os.chmod(OUT, 0o700)
agents = [x.strip() for x in open(a.agents) if x.strip()]
counts = collections.Counter(); path = OUT / "pulled.jsonl"
with open(path, "w", encoding="utf-8") as fh:
    for ag in agents:
        for m in a.months:
            y, mo = map(int, m.split("-")); lo = datetime.datetime(y, mo, 1)
            hi = datetime.datetime(y + (mo == 12), mo % 12 + 1, 1)
            for direction in ("INBOUND", "OUTBOUND", None):
                q = {"agent_id": ag, "creation_date": {"$gte": lo, "$lt": hi}}
                if direction: q["metadata.call_direction"] = direction
                else: q["metadata.call_direction"] = {"$exists": False}
                cur = db.call_dispositions.find(q, {"call_id": 1, "agent_id": 1, "duration": 1, "creation_date": 1, "chat_history": 1,
                                                    "metadata.call_direction": 1, "disposition": 1, "outcome": 1}
                                                ).sort("creation_date", -1).limit(a.per_stratum)
                for d in cur:
                    d.pop("_id", None); md = d.pop("metadata", {}) or {}
                    d["direction"] = (md.get("call_direction") or "").lower() or None; d["month"] = m
                    fh.write(json.dumps(d, ensure_ascii=False, default=str) + "\n"); counts[(m, d["direction"])] += 1
os.chmod(path, 0o600)
print(json.dumps({"calls": sum(counts.values()), "by_month_direction": {f"{k[0]}/{k[1]}": v for k, v in sorted(counts.items(), key=str)}}))
