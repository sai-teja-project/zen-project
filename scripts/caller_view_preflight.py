"""caller-view-sync/1 pre-flight (GOLD-T1b item 0). Offline, no model: rebuild each plan's world exactly as zen-v3 does (situation,
remap_ids, vary_records) and compare (a) the PRE-sync caller view GOLD-T1 used (customer_view(sit), pre-remap) and (b) the synced view
with the sandbox. Prints counts and field kinds only, never conversation text. Exit 1 if any synced view mismatches.
Usage: caller_view_preflight.py <run_dir_with_plans.json> [--json out.json]"""
import importlib.util, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))


def world_for(plan):
    spec = importlib.util.spec_from_file_location("v2_run", ROOT / "scripts/v2_run.py"); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    from zen.engine.v3 import prepare_world
    sit = m.feasible_situation(plan)
    return sit, *prepare_world(plan, sit)


def main(argv):
    from zen.engine import caller_sync as CS
    from zen.simulation.situation import customer_view
    plans = json.loads((Path(argv[0]) / "plans.json").read_text())
    plans = plans.get("plans", plans) if isinstance(plans, dict) else plans
    rows = []
    for p in plans:
        sit, world, mp = world_for(p)
        old = CS.mismatches({**customer_view(sit), "your_records": {}}, world.initial_state, sit, orig=world._orig_state)
        new = CS.mismatches(CS.synced_view(sit, world, mp), world.initial_state, sit, orig=world._orig_state)
        kind = lambda xs: sorted({x.split(" ")[0] if not x.startswith(("vehicle", "customer")) else " ".join(x.split(" ")[:2]) for x in xs})
        rows.append({"plan_id": p["plan_id"], "archetype": p["archetype"], "pre_sync_mismatches": len(old), "pre_sync_kinds": kind(old),
                     "synced_mismatches": len(new), "synced_kinds": kind(new)})
        print(f"{p['plan_id']} {p['archetype']:28s} pre-sync {len(old):2d} {kind(old)}  synced {len(new)} {kind(new)}")
    n_old = sum(r["pre_sync_mismatches"] > 0 for r in rows); n_new = sum(r["synced_mismatches"] > 0 for r in rows)
    print(f"caller-view pre-flight: {n_old}/{len(rows)} calls mismatched with the pre-sync view; {n_new}/{len(rows)} with the synced view")
    if "--json" in argv: Path(argv[argv.index("--json") + 1]).write_text(json.dumps(rows, indent=1))
    return 1 if n_new else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
