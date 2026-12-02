# M-META amendment A1: deployments, sandbox and prompts (owner-approved, 2026-12-01)

Owner-approved change to the candidate-facing interface. Recorded verbatim in `docs/M_META.md` Part 4. Summary of what it changes:

1. Every CallInfo has exactly one `deployment_id`. A deployment groups use cases with: business (brand, cities, hours), use cases and
   directions, a tool SUBSET of the canonical set, the KB (large KBs via `search_kb`), policies, and a sandbox scoped to its tools over
   a per-business world DB. Cross-use-case compositions only within one deployment's capabilities. Deployment list: proposed, owner approves.
2. Two static, versioned, frozen prompts per deployment: `production_prompt` (with behaviour rules) and `zen_prompt` (NO behavioural
   coaching). Code checks: zen_prompt has no behavioural instruction (rule list `BEHAVIOUR_RULES` + reviewer); both carry identical
   business facts and policies.
3. One fixed runtime context block per call (`runtime-context/1`), identical under both prompts. Static prompts never vary per call.
4. Validity assertion: each checkpoint's expected behaviour must be derivable from zen_prompt + runtime context + tool results;
   otherwise rejected/flagged.
5. Gold generation uses production_prompt; evaluation runs both conditions on the same items and reports the per-sub-axis gap as
   prompt dependence.
6. Live page shows prompt texts, versions and hashes per deployment; every CallInfo links to its deployment and both prompt versions.
7. Phase 0: schemas, validators, assertions, prompt templates (filled by authoring later) and the deployment proposal.
