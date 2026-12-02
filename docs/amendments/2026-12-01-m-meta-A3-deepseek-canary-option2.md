# M-META amendment A3: DeepSeek canary result, hold kept, pilot under option 2 (2026-12-01)

## Canary (owner decision 2026-12-01; cap $0.50; spent $0.0019)

- **Script:** `scripts/deepseek_canary.py`. Evidence is in `~/zen_experiments/deepseek-canary/result.json` and `api_ledger.jsonl`.
- **Profile:** `litellm-deepseek-v4.1-flash-panel`, pinned to deepinfra/fp8 with fallbacks off.
  - The unpinned `litellm-deepseek-v4.1-flash`, which the pilot design named, is refused by `hygiene.PINNED_ONLY`.
  - That refusal is why every pilot cell failed before sending a request.
- **Tokenizers:** DeepSeek-V3 `tokenizer.json`, and Gemma-3 `tokenizer.json` as a Gemini-family proxy. Both run locally.

| Check | Result | Pass? |
|---|---|---|
| (a) Routing identity (proxy metadata) | Host openrouter.ai, model `deepseek-v4.1-flash-or`, served family deepseek, deployment d82c35b342a78029. The canary's separate reasoning rule failed: 1,867 reasoning tokens for a one-word reply despite reasoning set to off | Identity: yes. Reasoning: no |
| (b) Prompt-token deltas, 3 fixed strings | Hindi +199, Tamil +229, digits +101. DeepSeek predicts 199/229/101 (exact); Gemma predicts 79/79/221 | yes |
| (c) Behavioural echo: output tokens of a fixed Tamil string | Echo exact. 427 output − 291 reasoning = 136 visible tokens. DeepSeek predicts 115, Gemma 41 | **inconclusive**: closer to DeepSeek, but outside the ±6 tolerance fixed before the run |

**On the baseline:** no earlier verified DeepSeek baseline exists in the repo.

**Decision, per the owner's rule (lift only if all three match):** the **hold stays**.
- The tolerance is not widened after the result.
- Seeing (b), a future canary could fix the echo check in advance, for example by counting visible tokens with the end-of-turn token included. Changing it needs the owner's approval.

## Pilot under option 2 (owner decision 2026-12-01; cap $12)

- **Authors:** Opus (`engine-claude-opus`) and Sonnet (`litellm-sonnet`).
- **Reviewer:** Gemini (`litellm-gemini-3.7-flash`). (Corrected by amendment A5: Gemini is NOT advisory-only; both reviewers must accept.)
- **Second review:** the other Anthropic model reviews each item (`Run.second_reviewer`).
  - An item is accepted only if both reviewers accept.
  - Every disagreement is recorded and reported.
- **Spend:** same $12 cap, with the pilot-wide projection stop.

## Option 3 (follow-up proposal; not added)

**Goal:** a third reviewer family that is neither Anthropic nor Google, for example OpenAI or Qwen.

**Setup steps:**
1. Get a priced, provider-pinned route on the LiteLLM proxy, or a direct API key.
2. Add a profile in `configs/providers/profiles.yaml` with `family`, `pricing` (from the provider's price page on the day) and pinning.
3. Add its alias to the `hygiene` allowlist (an owner decision).
4. Run the same three-part canary, with the matching local tokenizer: `o200k` (tiktoken) for OpenAI, or the Qwen `tokenizer.json`.
5. Lift any hold only when all three checks match.

**Pricing:** not verified here. It is read from the provider's price page at setup and recorded in the profile with its source.
