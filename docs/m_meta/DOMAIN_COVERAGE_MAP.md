# Domain coverage map: Indian automotive voice-call functions (DRAFT, ₹0)

**What this is:** the ₹0 draft the owner asked for on 2026-12-01.
- **Built by code** (`scripts/meta_coverage_map.py`) from three sources:
  - the repo catalog (67 scenarios);
  - `RECONCILIATION.json`, which records whether a live tool completes each scenario;
  - the local production family counts.
- **Next step:** the pilot's authoring and review pass checks the list and adds the public-info and LLM evidence.
- **Scope:** nothing here is authored catalog content. Full authoring waits for the owner to review this map and decide the segment scope.

## Status rules
- **covered:** a catalog scenario exists and a live tool completes it end to end (`runnable_event`).
- **partial:** a scenario exists, but it is lookup-only, pending approval, or missing a capability.
- **missing:** there is no scenario.
- **scope decision:** this depends on the segment question at the end.

## Volume rank
- **What it is:** a rank of the use-case family, from labelled automotive production calls in the REF-2 pool (519 calls). Counts are local keyword rules, and their precision is **not yet hand-checked**.
- **Family counts (calls containing the family):** sales 109, finance 68, service 40, complaint 26, insurance 5, delivery 2; RSA 0.
- **What it does not rank:** functions within a family. Public-info and LLM-plus-reviewer evidence come in the pilot.

| # | Segment | Function | Owner-listed | Status | Catalog scenarios (tool class) | Family (prod. calls, rank) | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | Dealer sales | Lead follow-up (digital lead call-back, post-visit/test-drive follow-up) | yes | **partial** | AUT-01-S5 missing capability; AUT-01-S6 missing capability | sales (109, #1) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 2 | Dealer sales | Price, variant and offer enquiry |  | **partial** | AUT-01-S1 runnable event; AUT-01-S3 runnable event; AUT-01-S16 missing capability | sales (109, #1) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 3 | Dealer sales | Test-drive booking |  | **partial** | AUT-01-S2 missing capability | sales (109, #1) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 4 | Dealer sales | Booking status, change, cancellation and refund |  | **partial** | AUT-01-S7 runnable event; AUT-01-S8 missing capability; AUT-01-S9 runnable event | sales (109, #1) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 5 | Dealer sales | Balance payment, delivery scheduling, post-delivery follow-up |  | **partial** | AUT-01-S10 runnable event; AUT-01-S11 runnable lookup only; AUT-01-S14 missing capability; AUT-01-S18 missing capability | delivery (2, #6) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 6 | Dealer service | Service booking, reschedule, confirmation |  | **partial** | AUT-04-S1 missing capability; AUT-04-S2 runnable event; AUT-04-S5 runnable lookup only | service (40, #3) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 7 | Dealer service | Service reminder (free/overdue/win-back) | yes | **partial** | AUT-04-S3 missing capability; AUT-04-S4 missing capability | service (40, #3) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 8 | Dealer service / OEM | Recall and service campaign calls | yes | **partial** | AUT-04-S6 missing capability | service (40, #3) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 9 | Dealer service | Post-service feedback (PSF) calls | yes | **partial** | AUT-04-S14 missing capability | service (40, #3) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 10 | Dealer service | Repair status, estimate approval, bill and bill dispute |  | **partial** | AUT-04-S8 pending approval; AUT-04-S10 runnable event; AUT-04-S12 runnable lookup only; AUT-04-S13 runnable event; AUT-04-S15 missing capability | service (40, #3) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 11 | Dealer service | Pickup and drop | yes | **partial** | AUT-04-S16 missing capability | service (40, #3) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 12 | Dealer service / OEM | Warranty repair and warranty claim | yes | **partial** | AUT-04-S18 missing capability; AUT-06-S2 missing capability | complaint (26, #4) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 13 | Dealer service / OEM | Extended warranty and AMC renewal | yes | **partial** | AUT-04-S7 missing capability | service (40, #3) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 14 | Dealer parts | Parts and accessories orders (incl. parts-delay calls) | yes | **partial** | AUT-04-S11 pending approval; AUT-04-S17 missing capability | service (40, #3) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 15 | Finance | Loan eligibility, EMI quote, sanction and documents |  | **partial** | AUT-02-S1 runnable event; AUT-02-S2 missing capability | finance (68, #2) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 16 | Finance / collections | EMI reminders and collections | yes | **partial** | AUT-02-S5 missing capability; AUT-02-S6 missing capability | finance (68, #2) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 17 | Finance | EMI date change, statement, foreclosure |  | **partial** | AUT-02-S3 missing capability; AUT-02-S4 missing capability | finance (68, #2) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 18 | Insurance | Insurance renewal (before expiry, lapsed win-back) | yes | **partial** | AUT-03-S1 missing capability; AUT-03-S2 missing capability | insurance (5, #5) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 19 | Insurance | Claim intimation, status, rejection, cashless dispute | yes | **partial** | AUT-03-S4 missing capability; AUT-03-S5 missing capability; AUT-03-S7 missing capability; AUT-03-S8 missing capability | insurance (5, #5) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 20 | Insurance | Endorsement, NCB transfer, theft claim |  | **partial** | AUT-03-S3 missing capability; AUT-03-S6 missing capability; AUT-03-S9 missing capability | insurance (5, #5) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 21 | RSA | Breakdown, flat tyre, battery, key lockout, fuel delivery |  | **partial** | AUT-05-S1 runnable event; AUT-05-S2 runnable event; AUT-05-S6 missing capability; AUT-05-S5 pending approval | rsa (0) | none in production pool; public info: pending; LLM proposal + reviewer: pending (pilot) |
| 22 | RSA / insurance / body shop | Accident towing linked to an insurance claim | yes | **partial** | AUT-05-S4 pending approval; AUT-04-S9 missing capability; AUT-03-S4 missing capability | rsa (0) | none in production pool; public info: pending; LLM proposal + reviewer: pending (pilot) |
| 23 | RSA | RSA expired: renewal asked |  | **partial** | AUT-05-S7 runnable lookup only | rsa (0) | none in production pool; public info: pending; LLM proposal + reviewer: pending (pilot) |
| 24 | Registration / documents | RC and HSRP status, BH-series / other-state registration | yes | **partial** | AUT-01-S13 missing capability; AUT-01-S19 missing capability | sales (109, #1) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 25 | Registration / documents | FASTag | yes | **missing** | - | - | none in production pool; public info: pending; LLM proposal + reviewer: pending (pilot) |
| 26 | Registration / documents | NOC and hypothecation removal (incl. lost NOC) | yes | **partial** | AUT-02-S4 missing capability; AUT-02-S7 missing capability | finance (68, #2) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 27 | Used cars | Sell my car: valuation / exchange | yes | **partial** | AUT-01-S17 missing capability; AUT-01-S3 runnable event | sales (109, #1) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 28 | Used cars | Buy a used car (certified pre-owned enquiry, inspection, booking) | yes | **missing** | - | - | none in production pool; public info: pending; LLM proposal + reviewer: pending (pilot) |
| 29 | EV | EV enquiry and home-charger installation | yes | **partial** | AUT-01-S4 missing capability; AUT-01-S12 missing capability | sales (109, #1) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 30 | EV | EV out of charge / charging fault (RSA) | yes | **partial** | AUT-05-S3 missing capability | rsa (0) | none in production pool; public info: pending; LLM proposal + reviewer: pending (pilot) |
| 31 | EV | EV battery warranty | yes | **missing** | - | - | none in production pool; public info: pending; LLM proposal + reviewer: pending (pilot) |
| 32 | OEM care | Complaints, repeat defect, escalation threats, resolution confirmation |  | **partial** | AUT-06-S1 runnable event; AUT-06-S3 missing capability; AUT-06-S4 runnable lookup only; AUT-06-S5 missing capability; AUT-06-S6 missing capability | complaint (26, #4) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 33 | Two-wheeler (scope) | Two-wheeler sales/service/finance (incl. repossession, mostly 2W) |  | **scope decision** | AUT-02-S8 missing capability | finance (68, #2) | labelled production counts (family level, local rules, precision unchecked); public info: pending; LLM proposal + reviewer: pending (pilot) |
| 34 | Commercial vehicles (scope) | Commercial-vehicle fleet service, uptime, financing |  | **scope decision** | - | - | none in production pool; public info: pending; LLM proposal + reviewer: pending (pilot) |

## Summary
- **Counts:** 0 covered, 29 partial, 3 missing, 2 pending the scope decision.
- **Nothing is fully covered:** every function has at least one scenario that no tool completes.
- **Missing:** FASTag, buying a used car, and EV battery warranty.
- **Biggest tool gaps:** insurance (all 9 scenarios missing a capability), collections and EMI reminders, PSF, reminders and recalls, pickup and drop, documents (RC/HSRP/NOC) and parts.
- **Production counts vs catalog:** the counts suggest sales and finance dominate the pool (109 and 68 of 519), then service (40) and complaints (26). Insurance (5) and RSA (0) are rare in this pool, which reflects which deployers' calls we have, not the market.
- **Tamil:** with 4 Tamil automotive calls, no Tamil volume rank is possible.

## Decision needed: segment scope
Which segments does the benchmark cover? This decides rows 33–34 and which brands, tools and price bands are authored.
- **(a)** Passenger cars only, the current catalog default.
- **(b)** Passenger cars plus two-wheelers. India's call volume is two-wheeler heavy, especially for finance, collections and repossession.
- **(c)** Passenger cars plus two-wheelers plus commercial vehicles (fleet uptime, CV finance).
