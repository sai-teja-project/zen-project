# Amendment 20 (2026-12-01, approved by the owner with one change): scenario rules found by the first slice authoring run

The slice run stopped on its schema-failure alarm in the scenarios layer (2 of 5 attempts; $0.878 of $6 spent). Causes, all in
amendment 19 or the author instructions:
1. "situation_template" was read as the template text (both schema failures). Now stated: it is the id.
2. Amendment 19 required every reused slot to be captured first, which forced an OUTBOUND call to ask the customer for the job card
   number; a reviewer rejected exactly that. New: Scenario.record_slots (values the agent already holds); reusable, never asked.
3. There is no greeting step kind; one scenario opened with a "close" step. Now rejected, and stated to authors.

The stopped scenarios attempt is kept (scenarios_attempt1) and counts against the cap; scenarios are authored afresh.
Tests: tests/gate_kats/test_les_046_050.py (a20_*).

## Owner change (2026-12-01): record slots are verified at compile time
- a_record_slots: every record_slots value of every scenario in the composition must be in the agent view of the compiled call, for its
  direction: on-screen records, outbound preloaded fields, or caller_id. Otherwise CompileError.
- Outbound preloaded record keys are decided by code from the tool contracts (*_id that a path tool reads by or takes from records),
  never from what a scenario claims. Inbound screens stay empty.
- The author rule now names the allowed values.

## Slice runner fix
The planned chain joined an inbound scenario to an outbound one, which meta-transitions/2 rejects. It is now status enquiry ->
reschedule (both inbound). No transition had been authored yet.
