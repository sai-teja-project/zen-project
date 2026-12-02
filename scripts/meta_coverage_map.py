"""meta-coverage-map/1 (owner 2026-12-01): ₹0 DRAFT domain coverage map of Indian automotive voice-call functions, built by code from
existing metadata only (repo catalog, RECONCILIATION.json tool classes, tools.yaml) and the local production family counts.

Status per function:
- covered  : a catalog scenario exists AND RECONCILIATION classes it runnable_event (a live tool completes it);
- partial  : a scenario exists but is lookup-only, pending, or missing a capability (no tool completes it);
- missing  : no catalog scenario;
- scope    : depends on the owner's segment decision (two-wheelers / commercial vehicles).
Volume rank: from labelled production counts at use-case-family level only (local keyword rules, precision NOT yet hand-checked);
within a family the order is unranked. Rows marked "public info / LLM proposal + reviewer: pending" get their evidence in the pilot.
The function list itself is a draft for review, not catalog content; the pilot authors and reviews it.
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
FAMILY_N = None   # filled at run time from the local miner

# (segment, function, family for production rank, catalog scenario ids, owner-required)
ROWS = [
    ("Dealer sales", "Lead follow-up (digital lead call-back, post-visit/test-drive follow-up)", "sales", ["AUT-01-S5", "AUT-01-S6"], True),
    ("Dealer sales", "Price, variant and offer enquiry", "sales", ["AUT-01-S1", "AUT-01-S3", "AUT-01-S16"], False),
    ("Dealer sales", "Test-drive booking", "sales", ["AUT-01-S2"], False),
    ("Dealer sales", "Booking status, change, cancellation and refund", "sales", ["AUT-01-S7", "AUT-01-S8", "AUT-01-S9"], False),
    ("Dealer sales", "Balance payment, delivery scheduling, post-delivery follow-up", "delivery", ["AUT-01-S10", "AUT-01-S11", "AUT-01-S14", "AUT-01-S18"], False),
    ("Dealer service", "Service booking, reschedule, confirmation", "service", ["AUT-04-S1", "AUT-04-S2", "AUT-04-S5"], False),
    ("Dealer service", "Service reminder (free/overdue/win-back)", "service", ["AUT-04-S3", "AUT-04-S4"], True),
    ("Dealer service / OEM", "Recall and service campaign calls", "service", ["AUT-04-S6"], True),
    ("Dealer service", "Post-service feedback (PSF) calls", "service", ["AUT-04-S14"], True),
    ("Dealer service", "Repair status, estimate approval, bill and bill dispute", "service", ["AUT-04-S8", "AUT-04-S10", "AUT-04-S12", "AUT-04-S13", "AUT-04-S15"], False),
    ("Dealer service", "Pickup and drop", "service", ["AUT-04-S16"], True),
    ("Dealer service / OEM", "Warranty repair and warranty claim", "complaint", ["AUT-04-S18", "AUT-06-S2"], True),
    ("Dealer service / OEM", "Extended warranty and AMC renewal", "service", ["AUT-04-S7"], True),
    ("Dealer parts", "Parts and accessories orders (incl. parts-delay calls)", "service", ["AUT-04-S11", "AUT-04-S17"], True),
    ("Finance", "Loan eligibility, EMI quote, sanction and documents", "finance", ["AUT-02-S1", "AUT-02-S2"], False),
    ("Finance / collections", "EMI reminders and collections", "finance", ["AUT-02-S5", "AUT-02-S6"], True),
    ("Finance", "EMI date change, statement, foreclosure", "finance", ["AUT-02-S3", "AUT-02-S4"], False),
    ("Insurance", "Insurance renewal (before expiry, lapsed win-back)", "insurance", ["AUT-03-S1", "AUT-03-S2"], True),
    ("Insurance", "Claim intimation, status, rejection, cashless dispute", "insurance", ["AUT-03-S4", "AUT-03-S5", "AUT-03-S7", "AUT-03-S8"], True),
    ("Insurance", "Endorsement, NCB transfer, theft claim", "insurance", ["AUT-03-S3", "AUT-03-S6", "AUT-03-S9"], False),
    ("RSA", "Breakdown, flat tyre, battery, key lockout, fuel delivery", "rsa", ["AUT-05-S1", "AUT-05-S2", "AUT-05-S6", "AUT-05-S5"], False),
    ("RSA / insurance / body shop", "Accident towing linked to an insurance claim", "rsa", ["AUT-05-S4", "AUT-04-S9", "AUT-03-S4"], True),
    ("RSA", "RSA expired: renewal asked", "rsa", ["AUT-05-S7"], False),
    ("Registration / documents", "RC and HSRP status, BH-series / other-state registration", "sales", ["AUT-01-S13", "AUT-01-S19"], True),
    ("Registration / documents", "FASTag", None, [], True),
    ("Registration / documents", "NOC and hypothecation removal (incl. lost NOC)", "finance", ["AUT-02-S4", "AUT-02-S7"], True),
    ("Used cars", "Sell my car: valuation / exchange", "sales", ["AUT-01-S17", "AUT-01-S3"], True),
    ("Used cars", "Buy a used car (certified pre-owned enquiry, inspection, booking)", None, [], True),
    ("EV", "EV enquiry and home-charger installation", "sales", ["AUT-01-S4", "AUT-01-S12"], True),
    ("EV", "EV out of charge / charging fault (RSA)", "rsa", ["AUT-05-S3"], True),
    ("EV", "EV battery warranty", None, [], True),
    ("OEM care", "Complaints, repeat defect, escalation threats, resolution confirmation", "complaint", ["AUT-06-S1", "AUT-06-S3", "AUT-06-S4", "AUT-06-S5", "AUT-06-S6"], False),
    ("Two-wheeler (scope)", "Two-wheeler sales/service/finance (incl. repossession, mostly 2W)", "finance", ["AUT-02-S8"], False),
    ("Commercial vehicles (scope)", "Commercial-vehicle fleet service, uptime, financing", None, [], False),
]


def family_counts() -> dict[str, int]:
    sys.path.insert(0, str(REPO / "scripts")); import meta_mine_production as MM
    c: collections.Counter = collections.Counter()
    for l in open(MM.POOL):
        d = json.loads(l)
        if d.get("domain") == "automotive":
            for f in set(MM.label_turns(d.get("turns") or [])): c[f] += 1
    return dict(c)


def build(fam: dict[str, int]) -> list[dict]:
    rec = json.loads((REPO / "registries/domains/automotive/metadata_v2/RECONCILIATION.json").read_text())["scenarios"]
    order = {f: i + 1 for i, (f, _) in enumerate(sorted(fam.items(), key=lambda x: -x[1]))}
    out = []
    for seg, fn, f, ids, req in ROWS:
        classes = {i: (rec.get(i) or {}).get("class", "not in reconciliation") for i in ids}
        if seg.endswith("(scope)"): status = "scope decision"
        elif not ids: status = "missing"
        elif all(c == "runnable_event" for c in classes.values()): status = "covered"
        else: status = "partial"
        out.append({"segment": seg, "function": fn, "required_by_owner": req, "status": status, "scenarios": ids, "tool_classes": classes,
                    "family": f, "family_production_calls": fam.get(f, 0) if f else None, "volume_rank_family": order.get(f) if f else None,
                    "evidence": ("labelled production counts (family level, local rules, precision unchecked)" if f and fam.get(f) else "none in production pool")
                                + "; public info: pending; LLM proposal + reviewer: pending (pilot)"})
    return out


def main() -> None:
    fam = family_counts(); rows = build(fam)
    meta = {"version": "meta-coverage-map/1 (draft)", "family_counts_automotive_pool_519": fam, "rows": rows,
            "summary": dict(collections.Counter(r["status"] for r in rows))}
    (REPO / "registries/meta/domain_coverage_map_draft.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    print(json.dumps(meta["summary"]), json.dumps(fam))


if __name__ == "__main__":
    main()
