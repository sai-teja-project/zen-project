# Related work and positioning (draft — to be checked against the papers before any public claim)

Written from prior knowledge, not re-read in this session; every characterisation below must be verified against
the original papers/repositories before publication. No claim here says Zen is "first" or "only".

| work | what it does (as understood) | relevant lesson for Zen | overlap | possible Zen distinction |
|---|---|---|---|---|
| HELM (Stanford CRFM) | holistic, standardised scenarios × many metrics; transparent prompts, adapters and raw outputs | standardise candidate inputs and adaptation; report many metrics, not one score; publish raw outputs | standardised evaluation conditions, multi-metric reporting | cascaded voice-agent conditions, Indic multilinguality |
| τ-bench (Sierra) | tool–agent–user tasks in simulated domains (retail, airline); simulated user LLM; database-state checks; pass^k reliability | score on final environment state, not wording; measure reliability over repeated trials | environment-grounded tool use, policy following | frozen voice-pipeline checkpoints (STT effects, barge-in, no-input), Indic languages, sub-axis diagnosis |
| τ²-bench | extends τ-bench with dual control (user also acts on the environment), telecom domain | coordination with an acting user; compositional tasks | multi-party control, compositional tasks | — (Zen does not yet support adaptive multi-turn candidate play) |
| τ-Voice | NOT VERIFIED in this session — check whether it exists and what it measures before citing | — | possibly high (voice + tools) | must be established after reading it |
| LiveBench | frequently refreshed questions with objective answers to limit contamination | refreshable/reserved evaluation populations; objective scoring where possible | contamination mitigation | conversational, tool-grounded items |
| MT-Bench / Chatbot Arena | multi-turn questions judged by a strong LLM; documented judge biases (position, verbosity, self-enhancement) | LLM-judge biases must be measured; calibrate against humans | LLM-as-judge for open-ended responses | judges used only where deterministic checks cannot decide; calibration planned |
| Inspect AI (UK AISI) | open framework: tasks, solvers, scorers, sandboxes, logs | consider exporting Zen tasks as Inspect tasks for interoperability | evaluation harness design | — |

## Where Zen may contribute (claims to be tested, not asserted)
1. LLM behaviour under the observable effects of a cascaded voice pipeline (recognition errors, partial playback,
   no-input, late tool results) with complete-call context.
2. Six Indic languages with native-script and code-mixing conventions, generated independently rather than translated.
3. Authoritative-sandbox reference traces with signed observation logs and replay.
4. Diagnosis at sub-axis level with separate business, evaluation and diversity coverage accounting.

## Gaps relative to the related work (honest)
- No adaptive multi-turn candidate execution (τ-bench style) yet: whole-task success and reliability (pass^k) are not measured.
- No multi-model calibration yet (discriminative power, floor/ceiling unknown).
- No human calibration of the LLM judge yet.
