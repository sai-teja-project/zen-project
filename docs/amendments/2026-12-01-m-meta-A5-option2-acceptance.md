# M-META amendment A5: option-2 acceptance rule, stated correctly (owner correction, 2026-12-01)

## The rule

**Option 2 acceptance:** an item is accepted only if **both** Gemini (`litellm-gemini-3.7-flash`) and the non-authoring Anthropic model accept it.

**Gemini is not advisory-only.** A review from the author's own family (Anthropic) can never decide on its own.

**How each outcome is handled:**
- **Accepted by both:** accepted.
- **Rejected by both:** rejected.
- **The two disagree:** the item is not accepted, and it is **flagged to the owner** with both reviewers' reasons and the direction of the disagreement (Gemini accept / Anthropic reject, or the reverse).
- **A review that never parses:** under the strict parser (LES-036), the item is `review_failed`. It is not counted as accepted or rejected.

## Code versus wording

- **Code:** `src/zen/meta/authoring.py` already scored this way in the committed pilot code (dc3b700): `accept = gemini_accept and second_accept`.
- **Wording:** amendments A3 and A4, and my messages, called Gemini's verdict "advisory". That wording was wrong.
- **Effect:** no stored verdict changes because of this correction.

## Pilot report fields (scored from stored verdicts, no rerun, no spend)

Per layer and author:
- accepted by both;
- rejected by both;
- disagreements, by direction, with both reasons;
- review_failed;
- realism score gaps: Gemini minus Anthropic, giving the mean and the per-item list.
