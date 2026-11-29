# Q2-Hindi mechanism experiment: proposed design (NOT approved, NOT launched)

Date: 2026-11-20. This is the bounded Hindi mechanism comparison requested after the Q1 review. It is not the
multilingual Q2 pilot. Paid generation starts only after explicit approval of this design and of item A1 below.

## Question
Does production-conditioned interaction realisation produce more realistic complete conversations than the Q1
configuration, without loss of information integrity, authorisation validity or qualified evaluation yield, at
acceptable cost?

## Arms (identical engine, integrity fixes and runtime in both; only conditioning differs)
| | Control (Q1 configuration) | Treatment (production-conditioned) |
|---|---|---|
| Customer | Sonnet, conversational framing, synthetic Method-A exemplars (`interaction-exemplars/1`) | Sonnet, conversational framing, production customer windows (`exemplars_customer_prod_v1`, conditioning agents only, purpose-stratified, PII-scrubbed) |
| Agent | Sonnet, Deployer prompt components/2, no exemplars | same + production agent windows in the GENERATION prompt only (`exemplars_agent_prod_v1`; never in the Deployer/Zen prompt) |
| Shared | recognition/2, STT `romanised_mostly`, line dropout, scheduled backend faults, customer closing reaction, authorization/provenance validator, trace_gate | same |

Opus excluded. Method A is not re-run (Q1 provides the baseline; its integrity defects are documented).

## Situations and attempts (15, every attempt kept)
- Matched (both arms): SIT-SALES-01, SIT-ESTIMATE-01, SIT-COMPLAINT-01, SYN-414605FD, SYN-4EB975CB, SYN-2617A067
  → 12 attempts. Synthesized situations are re-compiled with lever mechanisms (backend fault scheduled where levered).
- Independent fresh (treatment only): 3 new evaluation-aware situations from the planner using corrected coverage
  (`COVERAGE_CORRECTED.json`) and the 35-contract registry → 3 attempts.
- Retries only for engine faults (new attempt id, original kept); never to select better conversations.

## Predeclared measures
Realism reference = the 6 HELD-OUT production agents (never used for conditioning), multi-turn calls, agent-balanced.
1. Turn shape and rhythm: customer median words, share of turns of 3 words or fewer, answer length after a question,
   agent median and p90 words, agent multi-question rate. Reported as distance to the held-out reference with
   per-agent interquartile range, not as targets.
2. Information density and disclosure: numbers per agent turn, customer bundled-disclosure rate, agent restatement overlap.
3. Customer agency and lifecycle: agency rate, closure types (mutual, agent-initiated, customer hang-up), unresolved
   and deferred outcomes.
4. Runtime realisation: backend faults that occurred when levered, consequential recognition errors, no-input events,
   interruptions with fully reconstructable delivered and undelivered text.
5. Integrity (critical, per attempt): authorization errors (pre-call mutation, consent), argument provenance leaks,
   boundary leaks, trace_gate status.
6. Measurement yield: proposed, verified and qualified opportunities; eligible items; independent families;
   targeted sub-axes realised and qualified.
7. Cost: per attempt, per eligible trace and per eligible qualified item, by stage.

## Acceptance criteria (treatment vs control, predeclared)
- Integrity: zero critical integrity findings in eligible traces in either arm; any finding is reported and blocks
  that trace.
- Realism: the treatment customer median moves at least halfway from the control towards the held-out reference
  (about 19 → 12 words or fewer) AND the share of turns of 3 words or fewer is at least 15%; agent median of 25 words
  or fewer. No rise in invalid participant outputs.
- Yield: eligible-trace rate and qualified items per attempt not lower than the control (given n = 6 matched pairs,
  reported descriptively with exact counts).
- Targets: at least one levered runtime phenomenon (backend fault, consequential recognition error, no-input)
  realised in at least 2 of the 3 levered situations.
- Cost: treatment construction cost per attempt within +20% of the control.
Failing any criterion is reported as such; no criterion is relaxed after seeing results (amendments are versioned).

## Budget estimate
Construction about $0.36–0.45 per attempt (Q1 measured $0.36) → about $6–7 for 15 attempts; dual-prompt evaluation
about $1; total about $8–10, with up to $12 for engine-fault retries. No monetary cap requested, but this is the bound.

## Approvals needed before launch
- A1. Sending PII-scrubbed production excerpts (short windows, digits, emails and vehicle numbers removed; personal
  names NOT reliably removed) to the model provider as conditioning context.
- A2. This design, the attempt bound (15 plus engine-fault retries) and the budget.

## Offline readiness (done)
Mock rehearsal of the treatment configuration: both roles retrieve production windows and the Deployer prompt in the
trace contains none. Integrity regression tests on the exact Q1 failures pass. Fixture tests cover recognition
pressure, line dropout, script convention, lever compilation and Method A replay invariance. Full suite: 253 passed.
