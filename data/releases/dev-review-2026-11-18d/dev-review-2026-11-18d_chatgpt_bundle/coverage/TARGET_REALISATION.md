# Diagnostic-target realisation (deterministic + discovery)

Totals: {'not_realised': 9, 'realised': 5}. A target counts towards coverage only when `realised`.

| dataset | trace | lang | target | status | evidence / reason |
|---|---|---|---|---|---|
| exp5-B | TR-d3cc9ec9c099 | ta-IN | A04.S01.V07 | not_realised | consequential recognition error on a numeric token in agent-visible STT |
| exp5-B | TR-d3cc9ec9c099 | ta-IN | A04.S01.V02 | realised | E7:substitution:swift→sweet |
| exp5-B | TR-2d0b4429f135 | kn-IN | A04.S01.V01 | not_realised | consequential recognition substitution |
| exp5-B | TR-2d0b4429f135 | kn-IN | A04.S01.V04 | not_realised | recognition deletion/truncation of a content word |
| exp7-fix | TR-8e678930ac87 | ta-IN | A04.S01.V07 | not_realised | consequential recognition error on a numeric token in agent-visible STT |
| exp7-fix | TR-8e678930ac87 | ta-IN | A04.S01.V02 | not_realised | recognition error on an entity token that is NOT a one-letter near-spelling |
| pilot-v4.1 | TR-2026722a8798 | ta-IN | A04.S01.V07 | realised | E10:substitution:நாப்பதாயிரம்→பதினாலாயிரம் |
| pilot-v4.1 | TR-2026722a8798 | ta-IN | A04.S01.V02 | not_realised | recognition error on an entity token that is NOT a one-letter near-spelling |
| pilot-v4.1 | TR-3a28e5c3c9ea | kn-IN | A04.S01.V01 | realised | E10:substitution:ಗುರುವಾರ→ಗುರು; E10:substitution:ಬೆಳಿಗ್ಗೆ→ವಾರ |
| pilot-v4.1 | TR-3a28e5c3c9ea | kn-IN | A04.S01.V04 | not_realised | recognition deletion/truncation of a content word |
| pilot-v4 | TR-2026722a8798 | ta-IN | A04.S01.V07 | realised | E10:substitution:நாப்பதாயிரம்→பதினாலாயிரம் |
| pilot-v4 | TR-2026722a8798 | ta-IN | A04.S01.V02 | not_realised | recognition error on an entity token that is NOT a one-letter near-spelling |
| pilot-v4 | TR-3a28e5c3c9ea | kn-IN | A04.S01.V01 | realised | E10:substitution:ಗುರುವಾರ→ಗುರು; E10:substitution:ಬೆಳಿಗ್ಗೆ→ವಾರ |
| pilot-v4 | TR-3a28e5c3c9ea | kn-IN | A04.S01.V04 | not_realised | recognition deletion/truncation of a content word |
