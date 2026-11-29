# compare-authors-v1: acceptance criteria and selection rule (written 2026-11-18, BEFORE any pilot output)

Frozen configs: FREEZE.json (sha256 in file). Smoke test (compare-smoke-v1) is a separate experiment and is not pooled.
Any change after the first pilot generation goes into AMENDMENTS.md with a version and date.

## Per trace (automatic)
- Accepted = zero validation errors (replay, signed sandbox log, grounding, consent, language/script, speakability,
  lifecycle, STT recognition-vs-normalisation). Every attempt is kept; retries carry -R2; at most 2 attempts per config.
- First-attempt acceptance counts only the first attempt.

## Per author
- Hard exclusion: any accepted trace with authoritative_observation_violated after retry, or first-attempt acceptance
  < 50%, or an accepted language count < 1 in any of the six languages.
- Selection metric: USD(author, all attempts) + USD(reviewer arm) divided by kept verified opportunities
  (verified by zen.evaluation.discovery.verify_proposal + reference check, after reference-defect exclusion).
  Ties within 20%: prefer higher first-attempt acceptance, then fewer logic defects.
- Provisional until native review: the winner is confirmed only if blinded native review (hi, ta, te, kn, ml, mr)
  does not rate it worse than the runner-up on naturalness or realism. No naturalness claim before that review.

## Reviewer arms (paired on identical traces)
- A = Gemini separate (reference), B = Gemini combined, C = Sonnet combined (cross-family check).
- Combine review and discovery in production only if B vs A: kappa(defect vs ok) >= 0.7 AND B's kept opportunities
  >= 90% of A's AND B's verification-rejection rate is not higher than A's by more than 10 points.
- If Gemini as reviewer of Gemini-authored traces disagrees with C on > 30% of verdicts, a same-family reviewer is
  not used for that author.
