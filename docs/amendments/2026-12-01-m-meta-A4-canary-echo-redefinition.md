# M-META amendment A4: redefined echo check; offline validation failed; no rerun; hold kept (2026-12-01)

## Owner decision

- **Redefine the echo check** before any rerun: predict visible output tokens using DeepSeek's real chat template and tokenizer, counting special and end-of-turn tokens the way the provider's `usage` field does.
- **Validate offline:** fit the method on the stored canary response only.
- **Tolerance:** pre-registered at ±6 and unchanged.
- **Rerun:** only if the method validates; it would use 3 new echo strings with a $0.05 cap.

## Method (pre-registered)

**Template:** DeepSeek-V3 `tokenizer_config.json` gives `'<｜Assistant｜>' + content + '<｜end▁of▁sentence｜>'`.
- `<｜Assistant｜>` is a prompt token.
- `<｜end▁of▁sentence｜>` (1 token) is generated.
- The reasoning wrapper is `<think>\n` (3 tokens) … `\n</think>\n\n` (4 tokens).

**Prediction:**
- predicted visible = tok(content) + 7 (wrapper) + 1 (EOS);
- observed visible = `usage.completion_tokens − completion_tokens_details.reasoning_tokens`.

## Offline validation on the stored canary response

- **What was stored:** `result.json` and `api_ledger.jsonl` kept usage only. The response text and reasoning text were not stored (cache off, no live directory). LES-037 records this.
- **What is known:** the content equals the echo string once whitespace is stripped (`echo_exact`).

| | Tokens |
|---|---|
| tok(echo, stripped) | 114 |
| Predicted visible (114 + 7 + 1) | **122** |
| Observed (427 − 291) | **136** |
| Residual | +14, outside ±6 |

**Residual sources ruled out:** the template is already counted; trailing whitespace is worth only ±1.

**Most likely cause:** the provider counts reasoning tokens in a way that doesn't add up exactly with the visible tokens. This can't be checked without the reasoning text.

**Result:** the redefined method does **not** validate offline. Per the owner's sequence, the canary is **not rerun**: it would test an unvalidated method, and its result is predetermined.

## Decision

- The **hold stays**.
- The pilot uses **option 2**: Opus and Sonnet author, Gemini reviews (advisory only), and the other Anthropic model must also accept.

## Proposed for later (needs owner approval; no spend now)

A method C that avoids the provider's reasoning split:
- store the full response (content + reasoning text);
- predict **total** completion tokens as tok(reasoning text) + 7 + tok(content) + 1;
- compare against `usage.completion_tokens`, with ±6 pre-registered;
- validate on new requests only.
