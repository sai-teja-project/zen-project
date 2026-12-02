# Proposal: a third reviewer family, neither Google nor Anthropic (not added; owner approval needed)

**Why:** in the pilot, Gemini accepted almost every item that an Anthropic reviewer rejected, and scored realism about +1 higher. A reviewer from a third family would give an independent check.

**Candidates:**
- **OpenAI:** a GPT-family reviewer model.
- **Qwen (Alibaba):** a Qwen instruct model, through a pinned provider route.

## Setup steps

1. **Route:** add a priced, provider-pinned route on the LiteLLM proxy, or a direct API key in the environment. No key is written to the repo.
2. **Profile:** add it to `configs/providers/profiles.yaml` with `family` (openai | alibaba), `pricing` (copied on the day from the provider's price page, with that source noted) and pinning (`allow_fallbacks: false`).
3. **Allowlist:** add the alias to `hygiene.ALLOWED`. This is an owner decision.
4. **Canary:** run the canary below. Its checks are fixed before it runs.
5. **Use:** only after the canary passes and the owner approves.

## Canary design (pre-registered; cap $0.05)

**(a) Routing:** the response metadata and headers must name the expected provider host and model path, with routing verified.

**(b) Tokenizer:** 3 fixed strings (Hindi, Tamil, digits); compare the prompt-token deltas over a base string.
- Each delta must match the family's tokenizer within ±3:
  - OpenAI: o200k via tiktoken;
  - Qwen: the model's `tokenizer.json`.
- Each delta must also differ from the Gemma-3 and DeepSeek-V3 predictions.

**(c) Total completion tokens:**
- **Stored:** the full response, both content and any reasoning text (lesson LES-037).
- **Prediction:** tok(reasoning text) + template tokens + tok(content) + end-of-turn tokens, against `usage.completion_tokens`, within ±6.
- **Validation:** the method is checked on the first request, then must hold on 2 new strings.

**Lifting the hold:** only if (a), (b) and (c) all pass.

## Pricing

Not verified here: it is read from the provider's price page at setup.

**Estimated reviewer cost:**
- **Per review:** about 5k input and 0.6k output tokens.
- **Per 100 reviews:** $0.2–1.5, depending on the model tier.
