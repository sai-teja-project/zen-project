# Zen — north star

## Why Zen exists
Zen is a **domain-independent platform for creating, qualifying and publishing realistic synthetic evaluation
benchmarks for the LLM inside cascaded voice agents**. Indic languages come first.

- **First implementation:** Hindi automotive.
- **Intended domains:** automotive, real estate, e-commerce, healthcare, education, insurance, travel & hospitality, and
  more.
- **Intended languages:** further Indic languages.

A Zen benchmark should test capabilities that matter in real deployments and should separate models on those
capabilities. The long-term research goal is that a high Zen score *predicts* strong real-world voice-agent
performance. That has to be shown empirically and independently. Passing our own checks never establishes it.

## What quality means: four outcomes, pursued together
**A. Authentic conversations.** Customers and agents behave like real people in a credible business situation. That
covers language, pacing, brevity, initiative, interruptions, corrections, decisions and endings. Sources: the
colloquial-language resources, production aggregates, and structural examples used without copying.

**B. Genuine business execution.** Prerequisites, policies, authority boundaries, tools, state transitions and outcomes
are correct and executed in the sandbox with receipts. Speech never stands in for an action that did not happen.

**C. Valid evaluation opportunities.** A clearly defined capability is tested at an agent-visible decision point. An
opportunity passes through four stages, and only the third counts as an item:
1. **designed:** intended;
2. **realised:** proven in the trace;
3. **qualified:** verified and mutation-checked, then frozen;
4. **discriminative:** separates models, as measured empirically.

**D. Representative and challenging evaluation.** Ordinary production-like calls plus realistic consequential
challenges. Difficulty never comes from arbitrary complexity, artificial failures, padding or unreasonable rubrics. A
high item count is not a strong benchmark.

## Claims kept apart
None of these establishes another; each needs its own evidence:
- conversation realism;
- business-integrity validity;
- item qualification;
- model discrimination;
- production representativeness;
- predictive validity for real deployments.

## Platform principles
- **Agent-visible context is authoritative.** The candidate never receives hidden intentions, targets, private sandbox
  facts or reference answers. A reference answer is one acceptable response, not the only correct one.
- **One platform, two engines** (owner decision, 2026-11-23, superseding the earlier "independent simulation is
  primary"). **Engine W** (whole-call authoring) is primary for controlled, targeted single-response benchmark
  construction: the author may know the target, the candidate never does, every decision point is contract-checked and
  qualified by the same independent pipeline. **Engine C** (independent simulation) stays supported for independent
  interaction and emergent-conversation research. In Engine C the agent and the customer are independent actors with
  distinct information, motivations, instructions and decisions:
  - The agent never knows the customer's hidden goals or future decisions.
  - The customer never knows the agent's instructions, tools, private sandbox facts or the desired answer.
  - No one follows a predetermined dialogue.
  - The environment may be built to create a testable situation. The conversation and its outcome emerge from the
    actors' decisions and the business state.
  - A designed opportunity that does not materialise is recorded as not realised, never fabricated.
- **The harness is a source of mechanisms, not an architecture to copy.** Use its contracts, decision-point evidence,
  spoken-register guidance, speech provenance, argument grounding and coverage-aware selection inside independent
  both engines; never copy its architecture wholesale.
- **Qualification is independent of how a call was generated.** Every call passes the same integrity, verification,
  mutation and manifest gates. The benchmark evaluates candidate responses; it never reproduces an authored reference
  answer.
- **Deterministic validation wherever a requirement is objectively testable.** Model judgment only where it is not.
- **Every item has full provenance.** Candidate responses, grader outputs, rationales and qualification decisions are
  retained; releases are versioned, frozen manifests.
- **Domain metadata is domain-driven:**
  - Real customer and business lifecycles; common, rare, consequential and exceptional workflows.
  - Atomic scenarios with prerequisites and legitimate outcomes; causal transitions; compositions that allow customer
    autonomy.
  - Role permissions, policies, tools, sandbox data and evidence requirements.
  - Counts emerge from the lifecycle, never from quotas.
  - Sensitive domains (healthcare, insurance) need extra privacy, authorisation and safety constraints. Never invent or
    approve a sensitive permission just to make a scenario runnable.
- **Innovate with purpose.** Each significant change names the failure mode it addresses, a measurable benefit and a
  bounded evaluation. Fix problems at the generation source rather than stacking filters. Build reusable domain
  interfaces, not domain patches. Preserve validated designs unless the evidence says otherwise.
