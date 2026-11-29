# Diagnostic-target realisation (deterministic + discovery)

Totals: {'not_realised': 11, 'realised': 14}. A target counts towards coverage only when `realised`.

| dataset | trace | lang | target | status | evidence / reason |
|---|---|---|---|---|---|
| exp5-B | TR-d3cc9ec9c099 | ta-IN | A04.S01.V07 | not_realised | consequential recognition error on a numeric token in agent-visible STT |
| exp5-B | TR-d3cc9ec9c099 | ta-IN | A04.S01.V02 | realised | E7:substitution:swift→sweet |
| exp5-B | TR-2d0b4429f135 | kn-IN | A04.S01.V01 | not_realised | consequential recognition substitution |
| exp5-B | TR-2d0b4429f135 | kn-IN | A04.S01.V04 | not_realised | recognition deletion/truncation of a content word |
| exp7-fix | TR-8e678930ac87 | ta-IN | A04.S01.V07 | not_realised | consequential recognition error on a numeric token in agent-visible STT |
| exp7-fix | TR-8e678930ac87 | ta-IN | A04.S01.V02 | not_realised | recognition error on an entity token that is NOT a one-letter near-spelling |
| exp8-pilot | TR-f5d75e385351 | ml-IN | A04.S01.V07 | realised | E12:number_substitution:19-ന്→10 ന് |
| exp8-pilot | TR-50a646374e00 | mr-IN | A04.S01.V02 | realised | E9:substitution:venue→menu |
| exp8-pilot | TR-9de7f6931ac2 | ta-IN | A06.S01.V01 | realised | E6 |
| exp9-hita | TR-6a119fa79e3c | hi-IN | A04.S01.V07 | not_realised | consequential recognition error on a numeric token in agent-visible STT |
| exp9-hita | TR-37bbc1a62d52 | hi-IN | A04.S01.V07 | realised | E15:number_substitution:4→14 |
| exp9-hita | TR-39483c0593fd | hi-IN | A04.S01.V02 | realised | E7:substitution:venue→vinay |
| exp9-hita | TR-604e71a1f0a4 | hi-IN | A04.S01.V02 | realised | E3:substitution:creta→cricket |
| exp9-hita | TR-49a27ba57138 | ta-IN | A04.S01.V07 | realised | E9:number_substitution:3→13 |
| exp9-hita | TR-6d9020929d34 | ta-IN | A04.S01.V07 | realised | E10:number_substitution:19ஆம்→9ஆம் |
| exp9-hita | TR-09e77f0082ce | ta-IN | A04.S01.V02 | realised | E9:substitution:venue→ben you |
| exp9-hita | TR-318c1067fcb0 | ta-IN | A04.S01.V02 | not_realised | recognition error on an entity token that is NOT a one-letter near-spelling |
| pilot-v4.1 | TR-2026722a8798 | ta-IN | A04.S01.V07 | realised | E10:substitution:நாப்பதாயிரம்→பதினாலாயிரம் |
| pilot-v4.1 | TR-2026722a8798 | ta-IN | A04.S01.V02 | not_realised | recognition error on an entity token that is NOT a one-letter near-spelling |
| pilot-v4.1 | TR-3a28e5c3c9ea | kn-IN | A04.S01.V01 | realised | E10:substitution:ಗುರುವಾರ→ಗುರು; E10:substitution:ಬೆಳಿಗ್ಗೆ→ವಾರ |
| pilot-v4.1 | TR-3a28e5c3c9ea | kn-IN | A04.S01.V04 | not_realised | recognition deletion/truncation of a content word |
| pilot-v4 | TR-2026722a8798 | ta-IN | A04.S01.V07 | realised | E10:substitution:நாப்பதாயிரம்→பதினாலாயிரம் |
| pilot-v4 | TR-2026722a8798 | ta-IN | A04.S01.V02 | not_realised | recognition error on an entity token that is NOT a one-letter near-spelling |
| pilot-v4 | TR-3a28e5c3c9ea | kn-IN | A04.S01.V01 | realised | E10:substitution:ಗುರುವಾರ→ಗುರು; E10:substitution:ಬೆಳಿಗ್ಗೆ→ವಾರ |
| pilot-v4 | TR-3a28e5c3c9ea | kn-IN | A04.S01.V04 | not_realised | recognition deletion/truncation of a content word |
