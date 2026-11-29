# Amendment 2026-11-27: Opus as an evaluated candidate

- **Owner instruction (2026-11-27):** the discrimination pilot evaluates Opus, Sonnet and DeepSeek v4.1 flash (provider pinned).
- **Before:** every Opus and Fable alias was hard-blocked in every project role (hygiene, owner decision 2026-11-24).
- **After:** `claude-opus-anthropic` is allowed only in `candidate-*` profiles, that is, as the model being evaluated. It stays
  blocked as author, caller, agent, judge, repair or any other engine role (`hygiene.CANDIDATE_ONLY`; test
  `test_opus_allowed_only_as_candidate`).
- **Routing check (2026-11-27):** one probe returned `x-litellm-model-api-base: https://api.anthropic.com`.
- **Still blocked:** the Fireworks aliases (DeepSeek v4 flash, GLM-5p3 flash, MiniMax-M3). A probe on 2026-11-27 showed all three
  are still served by Gemini 3.6 Flash.
