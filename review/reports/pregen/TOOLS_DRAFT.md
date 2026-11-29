# Canonical automotive tools: DRAFT for owner approval

53 tools cover all 97 metadata-v2 capabilities, each exactly once. 24 exist today, 29 would be new. R = lookup, W = changes state.

Rule: one lookup per record type; a separate W tool only when the effect or permission differs; one callback, transfer and document tool. Agents get only the 5-8 tools a package needs.

| Tool | Kind | Status | Capabilities merged | Scenarios using it |
|---|---|---|---|---|
| get_lead | R | NEW | lead_read, showroom_visit_read | 2 |
| get_vehicle_info | R | NEW | variant_info_read, ev_product_read | 2 |
| get_on_road_price | R | exists | vehicle_price_read, offer_read | 4 |
| get_quotation | R | NEW | quotation_read | 1 |
| send_quotation | W | exists | quotation_send_write | 1 |
| request_price_exception | W | NEW | price_exception_request_write | 1 |
| get_test_drive_slots | R | NEW | test_drive_slot_read | 1 |
| book_test_drive | W | NEW | test_drive_booking_write | 1 |
| get_exchange_valuation | R | exists | exchange_valuation_read | 2 |
| get_booking | R | exists | booking_read, payment_status_read, document_status_read, delivery_record_read, delivery_eta_read, registration_status_read, registration_eligibility_read | 11 |
| change_booking_variant | W | NEW | booking_variant_change_write | 1 |
| cancel_booking | W | exists | booking_cancel_write | 1 |
| get_delivery_slots | R | NEW | delivery_slot_read | 1 |
| schedule_delivery | W | NEW | delivery_schedule_write | 1 |
| get_loan | R | NEW | loan_account_read, loan_application_read, repayment_schedule_read, repossession_case_read | 7 |
| get_emi_quote | R | exists | loan_quote_read | 1 |
| get_foreclosure_quote | R | NEW | foreclosure_quote_read | 1 |
| request_loan_service | W | NEW | loan_service_request_write, noc_request_write, duplicate_noc_request_write, settlement_request_write | 4 |
| record_payment_commitment | W | NEW | collections_action_write, reminder_record_write | 2 |
| get_appointment | R | exists | service_booking_read, pickup_status_read | 3 |
| get_service_slots | R | exists | service_slot_read | 1 |
| book_service | W | NEW | service_booking_write, recall_booking_write, charger_appointment_write | 3 |
| confirm_appointment | W | NEW | appointment_confirmation_write | 1 |
| reschedule_appointment | W | exists | reschedule_write | 1 |
| cancel_appointment | W | exists | cancellation_write | 1 |
| get_service_record | R | NEW | service_history_read, service_entitlement_read, amc_status_read, amc_offer_read, recall_status_read, warranty_case_read | 6 |
| get_service_price | R | NEW | service_price_read, parts_quote_read | 2 |
| get_job_card | R | exists | job_card_read, repair_status_read, repair_estimate_read, bodyshop_case_read | 6 |
| get_delivery_estimate | R | exists | delivery_estimate_read, parts_eta_read | 2 |
| approve_estimate_items | W | exists | estimate_approval_write | 1 |
| get_bill | R | exists | final_bill_read | 2 |
| raise_bill_dispute | W | exists | bill_dispute_write | 1 |
| check_rsa_coverage | R | exists | rsa_cover_read | 6 |
| get_rsa_charges | R | exists | paid_assistance_quote_read | 1 |
| create_rsa_request | W | exists | roadside_request_write, tow_dispatch_write, onsite_dispatch_write, fuel_assistance_write, ev_assistance_write, paid_assistance_request_write | 6 |
| get_rsa_request_status | R | exists | rsa_request_read, dispatch_status_read | 1 |
| get_safety_triage | R | NEW | safety_triage_read | 1 |
| get_complaint | R | exists | complaint_read | 4 |
| create_complaint | W | NEW | complaint_create_write, damage_case_write | 3 |
| reopen_complaint | W | exists | complaint_reopen_write | 1 |
| escalate_complaint | W | NEW | complaint_escalate_write | 2 |
| confirm_complaint_closure | W | NEW | complaint_closure_confirmation_write | 1 |
| request_refund | W | NEW | refund_request_write | 1 |
| get_insurance_policy | R | NEW | insurance_policy_read, insurance_lapse_quote_read, insurance_renewal_quote_read, ncb_eligibility_read | 6 |
| request_policy_change | W | NEW | endorsement_request_write, ncb_transfer_request_write | 2 |
| get_claim | R | NEW | claim_status_read, insurance_claim_read | 4 |
| intimate_claim | W | NEW | claim_intimation_write, theft_claim_intimation_write | 2 |
| find_garage | R | NEW | garage_network_read | 1 |
| get_charger_info | R | NEW | charger_status_read, charger_subsidy_info_read | 2 |
| record_feedback | W | NEW | post_service_feedback_write, customer_feedback_write | 2 |
| send_document | W | exists | notification_send_write | 1 |
| schedule_callback | W | exists | callback_write | 4 |
| transfer_to_human | W | exists | escalation_write | 2 |

Existing tools with no capability of their own: ['get_customer_vehicles'] (kept; proposal below).


## Please decide

1. Merges that join several record kinds into one lookup (get_booking, get_loan, get_service_record, get_insurance_policy): one tool returning sections, or split?
2. request_loan_service joins NOC, duplicate NOC and settlement; intimate_claim joins theft and other claims; create_rsa_request joins all roadside help. Split any where authority differs?
3. Collections, settlement and repossession are legally sensitive: include in v1?
4. Which new W tools need a spoken confirmation before they run? Proposed: all except create_complaint, record_feedback, escalate_complaint.
5. The 5 pending catalogue rules (4 block packages).
