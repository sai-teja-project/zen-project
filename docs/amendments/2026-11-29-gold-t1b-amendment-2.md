# GOLD-T1b amendment 2 (owner, 2026-11-29): replace DeepSeek after a proxy routing change

**Why:** at the GOLD-T1b start, canary/1 refused the run. The LiteLLM proxy served `gemini-3.6-flash-public` for both DeepSeek aliases
(`litellm-deepseek-v4.1-flash-panel`, `litellm-deepseek-v4.1-flash-customer`; checked twice). A Gemini auditor is not allowed. No call
was generated; that start cost $0.01.

**Audit and blind check:** no strong OpenAI model is configured in `configs/providers/profiles.yaml` (`candidate-openai-compat` has no
model or key). Per the owner's rule this is **option 3**: Claude Opus 5.5 (`engine-claude-opus`, reasoning at the model default, A1
canary passed, family anthropic) is the **sole** blocking auditor, false-positive checker and blind-check judge. **Limitation:**
single-family audit. It is still cross-family from the agent (gemini-4-neon, Google).

**Discrimination probe** (only if at least 6 calls are spotless; otherwise skipped, as before):
- judge: Claude Opus 5.5 (non-Gemini);
- strong candidate: `candidate-vertex-gemini-4-carbon` (direct Vertex, callzen-experiments);
- weak candidate: `candidate-vertex-gemini-3.5-flash-lite` (direct Vertex).
The `candidate-` prefix keeps both out of engine roles (alias-allowlist/1). A1 canary, 2026-11-29: flash-lite **passed** (google,
130 reasoning tokens). Carbon **failed one criterion**: family google verified and the answer is correct, but Vertex reports no
reasoning tokens ("reasoning tokens not reported"). The canary is not relaxed; the probe runs only if carbon passes its canary at
probe time. Limitation: the candidates share the Gemini family with the agent that wrote the call prefixes. Vertex prices for both
candidates and for Neon are ASSUMED (Vertex returns no cost).

**Unchanged:** the $8.00 all-in cap ($0.97 spent before this amendment), every hard rule, gate, stop rule and acceptance criterion.
