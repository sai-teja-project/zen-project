# Opus prompt-cache probe (owner approval 2026-12-02; cap $0.05; run 2026-12-02)

Script: `scripts/opus_cache_probe.py` · evidence: `~/zen_experiments/opus-cache-probe/{PROBE_RESULT.json,api_ledger.jsonl}` (no conversation text; hashes and counts only).
The probe request is the first caller request of a stored **synthetic** GOLD-T5 call (system ≈ 3.0k tokens, user message small, `max_tokens` 60).

## Offline checks (no spend)
* **Prefix byte-stability:** across the 134 stored T5 caller requests each call has exactly **one** system-prompt hash (12 of 12 calls); the system block (template + synced view + style) is byte-identical within a call and differs across calls (the view is per call) → only within-call hits are possible.
* **Serialization, captured without sending** (`engine-claude-opus` vs `engine-claude-opus-cached`): same model alias, same system text hash, same user text hash, same `max_tokens`; **neither sends temperature, thinking/reasoning parameters or stop sequences**; no tools. Differences: chat-completions vs messages protocol; system as a chat message vs a top-level block list; message content string vs list of text blocks; `cache_control` on the system block (cached route only); the proxy translates the baseline OpenAI-format request to Anthropic format and **that translation is not observable here**.
* Minimum cacheable prefix: reference says **512 tokens** for Opus 5.5 ("check the prompt caching docs"); the prefix (3,006 tokens) is far above it, so the probe **does not test the minimum itself**.

## Paid probe (3 requests, estimated $0.0399; engine accounting)
| request | route | input total | cache write | cache read | uncached input | output | engine-est. cost | latency (ledger) |
|---|---|---|---|---|---|---|---|---|
| A1 | cached (Anthropic protocol) | 3,206 | **3,006** (5-min TTL) | 0 | 200 | 21 | $0.020313 | 1.23 s |
| A2 | cached, immediately after A1 | 3,206 | 0 | **3,006** | 200 | 21 | $0.003028 | 1.32 s |
| O1 | baseline (OpenAI-compatible) | 3,206 | 0 | 0 | 3,206 | 21 | $0.016555 | 1.10 s |
**Identity:** all three served by deployment `8dd9a69c7aa43b3b` (requested alias `claude-opus-anthropic`; response model `claude-opus-anthropic`; first-party host on the baseline route). **Prompt tokens agree across routes** (3,206 = 200 + 3,006), which is evidence the proxy forwarded the same prompt, **not proof of semantic equivalence** (outputs were not compared: sampling is not controlled, no claim is made).
**Protocol differences observed:** the Anthropic route reports `cache_creation_input_tokens` / `cache_read_input_tokens` and `cache_creation.ephemeral_5m_input_tokens`; the OpenAI route reports `prompt_tokens_details.cached_tokens` and `cache_creation_tokens` (both 0). `finish`: `end_turn` vs `stop`. The first request's wall time includes client setup (6.6 s) but provider-side latency was the same ≈ 1.1–1.3 s for all three.

## Pricing finding (important)
The proxy returned its own cost for the baseline request: **$0.013244** for 3,206 input + 21 output tokens, whereas the engine's price table ($5 in / $25 out, "derived 2026-11-27 from one probe, approximate") gives $0.016555. Solving gives **$4.00 / Mtok input and $20.00 / Mtok output** exactly (3,206 × 4 + 21 × 20 = 13,244 µ$). Consistent with the Anthropic reference's "cache read 0.05× = $0.20/Mtok" for Opus 5.5. **All historical Opus costs in the ledgers are overstated by 25 %** (T5 caller $2.68 → ≈ $2.15 at provider prices). Engine price tables are left unchanged for continuity and conservatism (the cap governor then over-reserves); provider-basis figures: cache read $0.20, 5-minute write $5.00 per Mtok. Provider-reported cost was available **only** for the baseline route (the cached route's proxy cost header was not captured by the engine client): provider-basis estimates for A1/A2 are $0.01625 / $0.00182 (measured token counts × measured prices). Total probe ≈ $0.031 provider basis / $0.0399 engine basis, under the $0.05 cap on both.

## Conclusions and limits
1. The cached route **works on this proxy for Opus** with the same deployment: write 3,006 / read 3,006 tokens; reads cost 0.05–0.10× input.
2. Expected effect on T5-equivalent caller input is as simulated in handoff section 15 (system-prefix saving ≈ 58–61 % of caller cost at engine prices; percentages unchanged on the provider basis).
3. **Not established:** semantic equivalence of the two routes (proxy translation unobservable; sampling uncontrolled); the 512-token minimum; cache behaviour under concurrent calls and TTL expiry beyond the observed immediate hit.
4. `engine-claude-opus-cached` is a **separate, explicitly identified candidate profile**; the Opus baseline (`engine-claude-opus`) is not replaced. Equivalence needs its own test (matched plans, identical drafts, quality verdicts) before it can substitute the baseline.
