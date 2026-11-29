# GOLD-T1: can zen-v3 produce spotless reference calls reliably? (2026-11-29)

**Verdict: FAIL.** 0 of 12 calls are spotless; the fail threshold is fewer than 6. As the milestone specifies, this is a report only, with no tuning and no rerun. The discrimination probe did not run, because there were no spotless calls to build it from.

## Setup (as amended by the owner)
- **Agent:** gemini-4-neon at HIGH thinking, via direct Vertex, with live sandbox tools and no result slots.
- **Caller:** Claude Opus 5.5 (profile `engine-claude-opus`). It works from structured caller records and a one-step beat queue that code advances.
- **Plants:** exactly one disruptive plant per call, injected by code: 3 each of tool_fault, no_input, barge_in and stt_confusion. Calls used the same scenario families as V3-T1 (seed 2001), with 6 hi-IN and 6 ta-IN.
- **Per-turn gates:** hard gates with up to 3 retries per turn. The gate reasons go only into the generator's private context.
- **Caller-drift fix:** the caller's own records and any ID the agent has already said are now in the comparison set. A hang-up while a beat is pending is a hard gate.
- **Style tightener:** a soft Neon rewrite, with numbers, dates and IDs locked and every hard gate re-run. The original is kept under its own ID.
- **Blocking audit:** Opus 5.5 and DeepSeek, and both must pass. The blind check used Opus 5.5 and DeepSeek. No Gemini model judged.
- **Code commits:** 55bac03, 56bb137, plus the canary fix.

## Results
| | GOLD-T1 |
|---|---|
| Spotless calls | **0 / 12** |
| Calls stored | 8. The other 4 failed on a Vertex HTTP 400 before anything was stored (see below). |
| Spend, all-in | **$1.78** (about ₹178) of the $8.00 cap. Neon and Hydrogen prices are ASSUMED, because Vertex returns no cost. |
| Projection after 2 calls | $0.084 per call, $4.01 projected including a $3.00 reserve, so the run continued |
| Cost per spotless call | undefined (0 spotless) |
| Retries by gate | claimed_success 8, caller_drift 5, result_fidelity 1 |
| Tightener | 10 triggered, 10 accepted, 0 rejected |
| Agent turns per stored call | 3–6. The 8–12 target was not reached: the agent ended calls early. |
| Batch length, all stored calls | median 17 words, p90 26 (reference p90 38): **meets the reference** |
| Question-ending rate, all stored calls | 0.452 (limit 0.35; reference 0.28): **above the limit** |
| Plants realised | no_input 3, barge_in 2, stt_confusion 2. tool_fault 0, because all 3 tool_fault calls were among the 4 lost calls. 5 organic caller acts and 1 stt_confusion were dropped unrealised. |
| Blind check | 0 pairs (no accepted calls) |
| Discrimination probe | not run (no spotless calls) |

**The criteria are judged on the spotless batch, which is empty.** So the length and question-rate criteria can't be met. The all-calls figures above are for information only.

**First rejecting gate in each call:**

| Call | Rejected by |
|---|---|
| 000, 008 | Vertex HTTP 400: a tool schema has a non-string enum, which Vertex rejects |
| 004, 006 | Vertex HTTP 400: parallel tool calls; the function-response parts don't match the call parts |
| 001 | per-turn stop: the caller invented an ID after 3 retries (caller_drift) |
| 002 | audit: repeated lines |
| 009 | audit: a promised wait time the tool never returned |
| 003 | authority: the customer's claim was presented as verified |
| 005 | promise: a send was promised but no send tool was called |
| 007, 011 | validator: tool_arg_unsupported |
| 010 | completeness: the call ended on the caller |

**Infrastructure defects (my adapter change, not engine quality).** Four calls never ran, because the new Vertex function-calling path doesn't do two things:
- it doesn't convert non-string enums in the tool schemas;
- it doesn't group several function responses into one turn.

These are fixable. Under the milestone rules they are reported, not fixed and rerun. Even if all 4 had been spotless, the count would be at most 4 of 12, still below the fail threshold of 6.

## Side by side
| | V3-T1 | V3-T2 | GOLD-T1 |
|---|---|---|---|
| Agent / caller | Sonnet low / Hydrogen | Sonnet low / Hydrogen | Neon HIGH / Opus |
| Clean or spotless calls | 1 / 12 | 0 / 12 | 0 / 12 |
| Spend | $0.962 | $0.803 | $1.78 |
| Agent p90 words | 47 | 32 | 26 |
| Question-ending share | 0.69 | 0.574 | 0.452 |
| Plants realised | 7 / 14 | 6 / 14 | 7 / 12 (none of the 3 tool_fault calls ran) |
| Most common rejection | script, length | per-turn: question rate, drift | API errors (4), audit (2), validator (2) |

## Limitations and integrity
- **Shared family (owner-noted):** the probe judge, Hydrogen, and the agent author, Neon, are both Gemini. The probe didn't run, so this didn't come into play here.
- **DeepSeek reasoning:** the reasoning-off profile spent 1,521 reasoning tokens in one canary probe and 332 in the next.
- **Records:** every attempt is kept with its own ID and reasons (`side.turn_attempts`). Generator identities are in `meta.generators`.
- **Integrity:** no hand edits were made, no production text was sent to any model, and there has been no human or native-speaker validation.
- **Where things are:** run directory `~/zen_experiments/gold-t1`. Call log: https://claude.ai/artifact/SFKX29GVQJgugJCJ4QdzF9
