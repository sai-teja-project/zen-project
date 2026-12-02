# Amendment 19 (2026-12-01): metadata fact references and scenario business flow (LES-046, LES-050)

Owner authority: "Fix LES-046/050 first if they affect these layers" (vertical slice pilot). Both affect scenarios, templates and
transitions in the slice. No frozen run, criterion or generated trace changes; no authored item is edited.

## LES-046
- The author rules list the approved sourced-fact ids exactly, or state that none exist (no literal placeholder to copy).
- An approved {fact:ID} is no longer reported as a malformed slot (unapproved ids still fail A6 first). "OTPs" is not a name.

## LES-050 (schema and compiler change)
- ScenarioPath.exits (outcome -> step) and Outcome.requires_tools are new.
- Rejected: outcome with no exit or on no path; promised tool not called before the exit; declared tool never called; result told before
  its call or before identity verification; slot reused before capture; OTP reused.
- The compiler runs a path only up to the planned outcome's exit, then closes. Before this, a declined call still contained the commit
  step.
- Stricter than the reviewers in one place: a reused slot must be captured by an earlier step, including on outbound calls.
- Previously authored scenario items do not carry exits and would now be rejected; the slice authors new ones.

Tests: tests/gate_kats/test_les_046_050.py; tests/meta unchanged and passing.
