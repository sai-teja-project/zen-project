# Dossier review items 4, 5, 6 (offline, ₹0; proposals only, no generation change)
Scripts: `scripts/caller_length_audit.py` (`docs/experiments/plant_confound/CALLER_LENGTH.json`), `scripts/readback_risk_audit.py` (`READBACK_RISK.json`). Data: GOLD-T4, GOLD-T5, equiv-b2 stored calls (44 calls). Counts only.

## Item 4: caller length
**Every length instruction the caller receives (7 sources)**
| # | Source | Says |
|---|---|---|
| 1 | `CALLER_SYS` template (`v3.py:135`) | "One short turn at a time ... often a few words" |
| 2 | colloquial STYLE slice (`for_customer`, first caller-side lines; 3 agent-behaviour lines now removed, item 3) | "many turns are one or two words"; "Spoken answers are short: a number, a name, 'हाँ', 'ok'"; "one thing at a time" |
| 3 | `caller_cadence_line` (production aggregate) | acknowledgements ~2 words, yes/consent ~1–2, id/number ~9 (p90 16–17), "other turns ~8 words (p90 33)" |
| 4 | `caller_realism.STYLE` paragraph (only with `ZEN_CALLER_REALISM=1`, on in every GOLD/screening env) | "real callers mostly speak in fragments ... most of the rest are a short phrase" |
| 5 | per-turn LENGTH note (`CR.length_note`) | "one or two words only" or "about lo-hi words", drawn from the all-turn distribution, not from the move |
| 6 | situation `speech_profile.verbosity` (inside YOUR SITUATION) | e.g. "Very low: one short sentence or fragment per turn" (10 of 34 caller views) |
| 7 | situation `constraints` | "Driving, so she can only give short answers" / "wants the call brief" (driving 1 of 34 views = 3%; any brief/short constraint 10 of 34 = 29%) |

**Conflicts:** (a) #4 "mostly fragments / short phrase" vs #3 "other turns ~8 words, p90 33" vs #5 bands up to 21–40 words; (b) #5 is move-agnostic: after an agent **consent** question 64 of 107 planned bands (60%) are above 2 words, while production yes/consent is ~1–2 words; after a statement 35% are drawn 1–2 words; (c) #6/#7 ("one short sentence", "driving") contradict an 11–20 or 21–40 band on the same turn; (d) #1 "often a few words" repeats #2/#4 with different thresholds.

**Adherence to the LENGTH note** (445 caller turns with a note; the accepted attempt): **75.3% within the band** (335); 24.7% over (110); 0 under. By band: 1–2 words 109 of 164 within (**55 exceed**, mean 2.3 words); 3–5: 84 of 110 (26 over); 6–10: 104 of 128 (24 over); 11–20: 22 of 26; 21–40: 16 of 17. The model overshoots a third of the one-or-two-word notes, never undershoots.

**Proposed single source of truth (not applied).** Move-conditioned bands from `caller_cadence_v1.json` `words_per_move`: the move is implied by the agent's last turn (consent / check-in / identity yes-no → `consent` band (1–2 words, p90 3–4); acknowledgement-only → `ack` (2, p90 3); value or id request → `id_giving` (9, p90 16–17); statement/other → `statement` (≈ 8, p90 33)). One LENGTH note per turn from that band; delete #4's "mostly fragments" sentence, #1's "often a few words", and the numeric words-per-move sentence of #3 (keep its consent/bridge words); keep #6/#7 out of the length decision (drop `verbosity` from the caller view or make it advisory-only). Optional soft check: a caller turn over 1.5× the band's p90 is regenerated once (same retry machinery). Expected effect: removes the consent-after-question 60% mismatch; the 1/3 overshoot of the 1–2 band is model behaviour and needs the check to fix.

## Item 5: agent prompt conflicts
**Length and question instructions in the assembled agent prompt (P2701-001, 105 lines)**
- SOP (`How to speak`, line 20): "usually one to three short sentences". Deployer coaching (line 48): "short, spoken, plain". `AGENT_NOTES` (line 105): "one point per turn, usually 12–20 words ... at most one question, and most turns do not end in a question". Three length rules with three different bounds.
- `VOICE_STYLE` (lines 53–58): "then hand the floor back (one question, or a pause)", "check what they understood", "offer the next step" (pro-question) vs `AGENT_NOTES` (anti-question): the conflict diagnosed on 12-02.
- Colloquial block: "Contrasting pairs from other service domains" (24 pairs) and skill lines on politeness.
- Recognition rules: line 44 "If a value you heard may be misrecognised, confirm it (read it back) before acting" (unconditional), line 57 "read back only what must be confirmed exactly (amounts, dates, names, numbers)", line 40 / P1 required read-backs before cancel (SOP). Lines 44 and 57 pull in opposite directions.

**Read-backs without actual recognition risk** (value confirmations = closing clause is a tag/confirm question carrying a digit string or id; 111 in 44 calls):
| class | count | share |
|---|---|---|
| real recognition risk (STT text differs from the clean text, or STT errors on that caller turn) | 55 | 50% |
| required before a gated action (kept regardless) | 14 | 13% |
| value already on screen (in the records or an earlier tool result) and no recognition difference | 32 | 29% |
| heard clean, no STT difference | 10 | 9% |
**42 of 111 (38%) had no actual recognition risk**, 32 of them because the value was already on the agent's screen. Caveat: "risk" counts any STT difference, including the planted stt_confusion.
**Proposal (not applied):** replace line 44 with a conditional: confirm a value only when it was just heard from the caller as digits or an id and not already in the records or already confirmed; keep the SOP gated read-backs. One length rule (12–20 words, one point per turn) replacing the three. (This is the same family as the consent gate; measure it with a paid equivalence test, it changes agent behaviour.)

## Item 6: cost settings
- **Caller prefix caching.** The layout is already cache-ready: the system block (template + synced view + style) is byte-identical within a call (12 of 12 calls; 3,006 tokens) and the per-turn history and notes sit in the user message. The cached route (`engine-claude-opus-cached`) measured write 3,006 / read 3,006 on the proxy and −55% per caller request in wave 1 (≈ ₹7.8 vs ₹20.4 per call at 80% reads by my estimate in the inventory). What is missing is not layout but route adoption; equivalence is unproven, so it needs a pooled test. Today's GOLD uses the uncached route.
- **Temperature per role: unset for every role** (`LLMRequest.temperature` is None everywhere; Claude routes also set `omit_sampling` because the proxy swapped models when a temperature was sent). Gemini roles run at the provider default; no per-role control exists. Recommendation: leave unset for the Claude route; for Gemini test an explicit low temperature only inside a screening setting (one factor).
- **Agent `max_tokens` and thinking.** Gold agent `max_tokens` 12,000 (never reached: mean output 5.8k per call over 16 requests, of which **5.0k (87%) is reasoning** at thinking HIGH); thinking budget is a level (HIGH), never a token budget. Agent cost per call ≈ ₹7.9: input 80k tokens (≈ ₹5.8, 48% already cached) and output ≈ ₹2.1, so the reasoning share is ≈ ₹1.9 per call. Thinking LOW could save at most that, with unknown effect on gates: a screening factor, not a free win.
- **Colloquial block size.** Agent guidance for hi-IN is ≈ 1,094 estimated tokens (3,646 chars): skills ≈ 500 (8 shared, 2 agent, 2 domain-layer) + **24 contrasting pairs from other service domains ≈ 610** (banking, real estate, telecom, insurance); ta-IN ≈ 1,762 (skills 948 + 23 pairs 830). Only 2 hi skills (1 ta) are domain-layer; the pairs are non-automotive by design. Trimming the pairs to 6 would cut ≈ 460 tokens (hi), ≈ 620 (ta): ≈ ₹0.5 per call (about 1.4% of ₹35). **"Without changing outputs" cannot be verified offline**: the block steers wording, so any trim is a content-changing lever and needs the pooled equivalence test. Not worth the risk before the larger levers (caller caching ≈ −₹12, caller model, thinking level).
