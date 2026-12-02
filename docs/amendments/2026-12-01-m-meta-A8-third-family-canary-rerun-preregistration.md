# M-META amendment A8: gpt-oss canary re-run, PRE-REGISTRATION (written before any check of this run)

Owner (2026-12-01, stage 1 screening): "gpt-oss only if its canary passes; canary approved, <= $0.50".

**Disclosure:** check (b) below was designed AFTER the first run (A7) failed it by exactly -4 tokens on all strings, which looks like a
per-backend template difference. It replaces deltas over a base call with differences between the strings themselves. The other checks
keep their A7 thresholds, with new echo strings.

Route: Vertex managed API `openai/gpt-oss-120b-maas`, region **us-central1 only**, existing service account (still unrotated).
Price ASSUMED $0.15 / $0.60 per 1M.

## Checks (all must pass; no tolerance is changed after the result)
- (a) routing: the response `model` names gpt-oss.
- (b) tokenizer: observed prompt-token differences Hindi - Tamil = 12 and Hindi - digits = 20, each within +/-3 (local gpt-oss
  tokenizer predictions; Gemma-3, DeepSeek-V3 and Qwen3 predict about 0, -30 and -126 for Hindi - Tamil).
- (c) completion: for 3 NEW echo strings, overhead = completion_tokens - tok(reasoning) - tok(content) is between 0 and 30 for all and
  differs by at most 6; echoes exact. Billed reasoning without reasoning text = inconclusive (not a pass).

A pass only allows gpt-oss as a SCREENING caller; it is adopted nowhere.
