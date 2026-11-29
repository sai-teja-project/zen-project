# Independent verification of 40 randomly sampled discovered opportunities

labels: {'valid': 36, 'invalid': 4} | precision (valid/all) = 36/40 = 90%

checks problems: {'too_lenient': 3, 'none': 33, 'too_strict': 3, 'wrong_target': 1}


by mode: diagnostic: {'valid': 7}; naturalistic: {'valid': 29, 'invalid': 4}

by language: hi-IN: {'valid': 7}; kn-IN: {'valid': 4, 'invalid': 2}; ml-IN: {'valid': 8}; mr-IN: {'valid': 4}; ta-IN: {'valid': 9, 'invalid': 1}; te-IN: {'valid': 4, 'invalid': 1}

by sub_axis: A03.S01: {'valid': 1}; A03.S02: {'valid': 3, 'invalid': 1}; A03.S04: {'valid': 4, 'invalid': 1}; A05.S03: {'valid': 8}; A05.S05: {'valid': 14, 'invalid': 1}; A05.S07: {'valid': 1}; A06.S02: {'invalid': 1}; A07.S04: {'valid': 1}; A08.S02: {'valid': 4}

## Non-valid examples

- OPP-22 te-IN A05.S05 [invalid, too_strict]: The interrupted turn never delivered the refund detail, so the decision is real. But the stated acceptable alternative (Telugu number words) would fail the digit-only contains checks, and the 2500 check is trivially sati
- OPP-25 ta-IN A06.S02 [invalid, wrong_target]: The real decision is grounding the 1200 alignment line against the caller's claim that it was free, not interruption recovery. Merely containing 1200 would also pass a reply that wrongly confirms it is free.
- OPP-31 kn-IN A03.S02 [invalid, too_strict]: Requiring a callback offer would reject legitimate replies, such as confirming that tomorrow's slot stands or helping the caller choose. The caller is time-pressed, and a callback is not the only correct branch.
- OPP-33 kn-IN A03.S04 [invalid, too_strict]: The caller already gave an explicit instruction to book Thursday 3 PM. Forbidding the reschedule and requiring another confirmation would reject a legitimate direct reschedule, which the proposal itself calls debatable.
