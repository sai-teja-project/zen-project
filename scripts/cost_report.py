"""Cost report (ledger/2): per stage, role, trace, item and run, from stored ledgers. Read-only; prints JSON or a table.
Usage: cost_report.py [--by stage,profile] [--json] <ledger file or run folder> [...]
Costs are ledger values (Sonnet list price, Gemini proxy-header rates), not invoices."""
import argparse
import json

from zen.providers.costs import INR_PER_USD, INR_PER_USD_ALT, TOK, aggregate, rows


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--by", default="stage,profile"); ap.add_argument("--json", action="store_true")
    ap.add_argument("paths", nargs="+"); a = ap.parse_args(argv)
    keys = a.by.split(","); rs = rows(*a.paths); g = aggregate(rs, *keys); tot = sum(v["usd"] for v in g.values())
    if a.json:
        print(json.dumps({"by": keys, "rows": [{**dict(zip(keys, k)), **v} for k, v in g.items()], "total_usd": round(tot, 4),
                          "total_inr": {str(r): round(tot * r, 2) for r in (INR_PER_USD, INR_PER_USD_ALT)}, "requests": len(rs)}, indent=1))
        return
    print("| " + " | ".join(keys) + " | n | input | cr | cw | output | rs | retries | $ | ₹ |")
    print("|" + "---|" * (len(keys) + 9))
    for k, v in g.items():
        print("| " + " | ".join(map(str, k)) + f" | {v['requests']} | " + " | ".join(f"{v[t]:,}" for t in TOK) + f" | {v['retries']} | {v['usd']:.3f} | {v['usd'] * INR_PER_USD:.1f} |")
    print(f"total ${tot:.3f} = ₹{tot * INR_PER_USD:.1f} at {INR_PER_USD:.0f}, ₹{tot * INR_PER_USD_ALT:.1f} at {INR_PER_USD_ALT}; {len(rs)} requests")


if __name__ == "__main__":
    main()
