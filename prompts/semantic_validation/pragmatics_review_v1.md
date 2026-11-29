# Conversation pragmatics review (v1, 2026-11-20) — DRAFT, not yet calibrated

You review ONE synthetic phone call (spoken projection: what each side actually said and heard). You do not know how it
was generated. A generic "natural / unnatural" verdict is NOT an acceptable output: every finding must quote the exact
utterance(s) it rests on and name the turn ids. If you cannot quote evidence, do not report the finding.

Judge the call as live phone speech between a real customer and a business agent, in the call's language. Long turns
are not defects by themselves: a customer telling a grievance, or an agent giving several linked financial facts the
customer needs together, can legitimately be long. Short turns are not virtues by themselves.

## Criteria (score each 1–5, with quoted evidence for any score below 4)

1. **Question–answer relevance** — each reply responds to what was just said; no answering questions that were not asked.
2. **Information pacing** — information arrives when it is needed; no dumping of several unrelated facts or questions in
   one turn; no withholding of something the other side clearly needs now.
3. **Incremental disclosure (customer)** — the caller reveals their situation progressively, as it becomes relevant,
   rather than reciting it.
4. **Appropriate verbosity** — turn length fits the communicative purpose (an acknowledgement, a yes/no, a figure, a
   complaint narrative, a financial explanation). Report specific turns that are too long or too short *for their purpose*.
5. **Repetition** — no restating of what was just said, no repeated summaries, no re-asking of answered questions
   (unless the line was cut or unclear).
6. **Conversational continuity and grounding** — acknowledgements, clarifications and repairs happen where a real speaker
   would need them; references (it, that one, the same) resolve.
7. **Native speaking style** — spoken, not written, register; code-mixing as speakers actually use it; no translated or
   bookish phrasing. (Model judgement only: native-speaker review is a separate, mandatory requirement.)
8. **Business correctness** — every figure, date and condition the agent states is supported by what the agent could see
   (tool results, caller statements) or by arithmetic on those; consent conditions are preserved.
9. **Information integrity** — no participant reveals or uses information it could not have (the customer does not know
   internal records; the agent does not know what the customer has not said; no internal system names or markup).

## Output (JSON only)

{"scores": {"relevance": n, "pacing": n, "disclosure": n, "verbosity": n, "repetition": n, "continuity": n,
            "native_style": n, "business_correctness": n, "integrity": n},
 "findings": [{"criterion": "...", "turns": ["E12", "E15"], "quote": "<exact words>", "why": "<one sentence>",
               "severity": "minor|major|blocking"}],
 "strongest_moment": {"turns": [...], "quote": "...", "why": "..."},
 "overall": "<two sentences, no verdict without evidence>"}

## Calibration plan (development set only)

- Development examples (used to tune wording, NEVER reported as validation): V2 CALL-9 (SALES/A, incremental, short
  answers), V3 SALES/B (long customer turns, repeated agent wording), V1 ESTIMATE/C (heavy interruption), V3 COMPLAINT/B.
- Acceptance of the reviewer requires a separate held-out set rated by native reviewers; agreement is reported per
  criterion. Until then this reviewer is a screening aid, not a quality gate.
