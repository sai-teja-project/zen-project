# Readiness-pilot acceptance criteria (written 2026-11-18 BEFORE any pilot output; frozen with FREEZE_v1.json)

Hard rules (any violation makes the affected trace ineligible, regardless of other scores):
H1 confirmed hidden-information leak · H2 unauthorised or unconsented state mutation · H3 authoritative observation
not reproduced by replay (sequence, payload, commit, state hash) · H4 coverage counted from an unsupported execution
mode · H5 diagnostic target credited without checked realisation. No trace becomes benchmark-eligible from
deterministic checks alone; eligibility additionally requires native review (not available in this pilot).

| gate | measure | preliminary criterion | type |
|---|---|---|---|
| 1 Generation infrastructure | attempts that produce a parseable trace; sandbox session used | ≥ 90% parseable; 100% sessions | criterion |
| 2 World/business plausibility | model+manual audit of initial states and outcomes | 0 implausible fixture findings not documented as synthetic | criterion |
| 3 Causal/observation correctness | replay equality per observation, commit flag, state hash; authoritative_observation_violated | 100% (H3) | hard |
| 4 Linguistic authenticity | native ratings (not available); model wording audit | reported only; no claim without native review | exploratory |
| 5 Conversational logic | logic_review_v3 per call | ≤ 1 call in 6 with `logic_defects` per batch; patterns diagnosed before next batch | exploratory (reviewer uncalibrated) |
| 6 Diagnostic target realisation | targets.check + discovery | ≥ 9/12 realised (vs 5/14 historical); every failure recorded, none reassigned | criterion |
| 7 Evaluation applicability | discovery proposals → deterministic verification → independent sample | verification pass rate and independent-validity reported; no minimum per call | exploratory |
| 8 Reviewer reliability | held-out set unchanged (15 items); no tuning on it | reported as is; any reviewer change is a new version evaluated on NEW held-out items | exploratory |
| 9 Structural diversity | distinct tool paths / outcomes per scenario vs corpus; matched calls not counted as independent | reported; no forced outcomes | exploratory |
| 10 Reproducibility | freeze hashes unchanged during the batch; replay deterministic | 100% | criterion |
| 11 Cost efficiency | tokens per attempted / accepted call / realised target / validated opportunity | stop before 2.9M total | hard budget |
| 12 Human validation | native/business/evaluation reviews completed | none yet → no eligibility claims | status |
| 13 Candidate evaluation infra | project → run → score on a pilot instance with deliberately wrong and legitimate-alternative responses | correct accept/reject on the probe set | criterion (deterministic probes; real candidate model only if access exists) |
| 14 Coverage expansion | variant-level before/after | reported exhaustively | exploratory |

Batch stop rule: if a batch shows a SYSTEMIC failure (same defect class in ≥ 2 calls, or any H1–H3), diagnose and fix
in a new versioned config/prompt before the next batch; never regenerate a call only because it differs from an
expected trajectory. Retries: at most 1 retry per configured call, and only for parse/infrastructure failures or
hard-rule violations; every attempt is kept.
