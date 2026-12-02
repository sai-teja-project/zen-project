# Amendment 22 (2026-12-01, owner-approved): scenario-graph validators, supported return types, approve tool contract

Owner: "Amendment 22 = deterministic scenario-graph validators (code + KATs from SC-SVC-2 and SC-SVC-4)"; the 60% reviewer-rejection alarm
stopped the slice run (3 of 5 scenario reviews). Option B (resetting the alarm window) was not approved.

## Validators (schema failures; the author retries)
One path per outcome (every outcome has exactly one path; every path lists exactly one outcome) - every step's requires only names
EARLIER steps - a declined/escalated/dropped exit does not depend (through requires) on a commitment or confirm step - the path's single
close step is last, comes after the exit and requires it, with nothing but the close after the exit - error branches either return to an
earlier retry loop (loop: true) or go to a LATER step that does not require the failed step; on_error belongs on tool_call steps -
every path ends - no literal figures in outcome texts - (with the tool specs) `compares` fields and informed results come from tools
called earlier on the path. KATs use the REAL rejected items (tests/gate_kats/slice_scenarios/): all the reviewers' structural
defects are reproduced by code. The compiler picks the path of the requested outcome; a scenario followed by another takes its
resolved path. Declined and escalated paths are shorter and may not reach 5 checkpoint sets: the compile retries other seeds.

## Consequence the owner should know
SC-SVC-1 and SC-SVC-3 were accepted by both reviewers under the OLD rules, but they share one path across outcomes, so they fail the new
rules too. ALL FOUR scenarios are regenerated (not only SC-SVC-2 and SC-SVC-4); the earlier attempts are kept and their cost counted.

## LES-059: return types
A tool's return fields must each be one of id, ref, date, price, amount, int, bool, slots, registration, model, or enum:a|b. Anything
else fails tool validation (author retries) and, if it ever reaches the world, raises (CompileError), never a placeholder. A record or
tool result that still holds a "<placeholder>" is a compile error. Amount fields must be named exactly as one of the domain's figure ranges
(checked at authoring). The mock catalog's one prose field (search_kb) became an int.

## Tool contract (owner decision 2)
approve_estimate_items records approvals AND declines: a `decision` enum param (approved|declined) per item and a `decision` enum
return. Checked by slice_author.tool_contract_problems and stated in the author request. Tools are re-authored within $0.40 (a layer cap
in the runner); the first attempt is kept.
