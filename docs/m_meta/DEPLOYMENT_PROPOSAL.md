# Deployment proposal (amendment A1)

**Status:** APPROVED by the owner on 2026-12-01, with fictional brands. Phase 1 also authors the missing tools under the tuple and semantic overlap checks, and fixes the 45 scenarios no tool completes and the 2 multi-capability tools.

## What this proposes

- **Structure only:** this proposes the grouping of use cases into deployments and each one's tool subset, using the existing catalog use cases (AUT-01..06) and the existing 25 tools.
- **Authored later:** business details, KB entries, policy texts and both prompts are written by the authoring layers in Phase 1 (`deployments`, `prompts`). They are not written by hand here.
- **Brands:** fictional, for every deployment.
- **Tool subsets:** no deployment holds all tools, and each subset is checked by `validators.deployment_problems`.

## Deployments

| Id | Deployment | Use cases (directions) | Tool subset (existing names) | Why |
|---|---|---|---|---|
| DEP-SERVICE | Dealer service line | AUT-04 workshop service (in + out), AUT-06 complaints at the dealer (in) | get_customer_vehicles, get_appointment, get_service_slots, reschedule_appointment, cancel_appointment, get_job_card, approve_estimate_items, get_delivery_estimate, get_bill, raise_bill_dispute, get_complaint, reopen_complaint, schedule_callback, transfer_to_human, search_kb | A dealer's service desk handles bookings, estimates, bills and service complaints on one number. Outbound covers reminders and estimate approvals |
| DEP-SALES | Dealer sales line | AUT-01 sales enquiry to delivery (in + out), AUT-02 loan at the dealer (in) | get_on_road_price, get_exchange_valuation, get_emi_quote, send_quotation, get_booking, cancel_booking, get_delivery_estimate, schedule_callback, transfer_to_human, search_kb | Showroom lines quote prices, exchange and dealer-arranged finance, and track bookings. Test drive and delivery sit here, as in v2 |
| DEP-RSA | RSA helpline (OEM/partner) | AUT-05 roadside assistance (in; outbound status call) | check_rsa_coverage, get_rsa_charges, create_rsa_request, get_rsa_request_status, transfer_to_human, search_kb | A separate business (RSA provider) with its own number. No chain to dealer scenarios without a shared channel |
| DEP-FINANCE | Finance / collections (financier) | AUT-02 vehicle loan (in + out: EMI reminders, collections) | get_emi_quote, schedule_callback, send_document, transfer_to_human, search_kb (+ loan-account tools to author) | Lenders run their own lines. **Gap:** no loan-account/statement/payment tool exists today, so these must be authored |
| DEP-INSURANCE | Insurance / renewal | AUT-03 motor insurance (in + out renewals) | send_document, schedule_callback, transfer_to_human, search_kb (+ policy/renewal/claim tools to author) | **Gap:** no insurance tools exist today (RECONCILIATION: missing_capability) |
| DEP-OEM-CARE | OEM customer care | AUT-06 complaints and warranty escalated to the OEM (in) | get_customer_vehicles, get_complaint, reopen_complaint, schedule_callback, transfer_to_human, search_kb (+ warranty lookup to author) | A distinct business from the dealer. Takes escalations the dealer could not close. Shared channel with DEP-SERVICE: the complaint record |

## Open points for you

- **Tools to author:** DEP-FINANCE, DEP-INSURANCE and DEP-OEM-CARE need new tools (loan account, policy/renewal/claim, warranty) authored in the `tools` layer. Each gets a unique canonical tuple.
- **Test drive and delivery:** these are in DEP-SALES. Your start list names them separately. They could be split into their own deployments if production shows separate lines; current production data cannot show it (no deployer metadata in the pool).
- **search_kb:** it does not exist yet. It is added to the canonical set as `(kb, read, by_query)`.
