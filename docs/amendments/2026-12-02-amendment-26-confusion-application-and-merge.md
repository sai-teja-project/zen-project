# Amendment 26: stt_confusion beats are realised only when the corruption is applied (beat-verify/3)

Owner decisions 2026-12-02: (1) a beat is "done" only when the corruption is applied to the recognised text, otherwise it is reported unrealised;
(2) planted realisation counts only application-verified plants; (3) QUALITY_FLOOR/1 approved with tolerances changed (see quality_floor.yaml).

**Defect (found in the Tamil baseline and wave 1, 2026-12-02).** `verify()` accepted an `stt_confusion` beat when the caller's line contained the beat's value or
a digit tail; the beat's `value` is None, so ANY digit in the line marked it done. The channel applies the planted corruption only when the clean value is a
literal in the heard text. Result: armed at turn 4, beat done, `planted_applied` empty (realised 0).

**Change.** `verify(..., applied=False)`: an `stt_confusion` beat is verified only by `applied` (side.planted_applied has this condition at this customer turn).
`settle()` computes `applied`. BEAT_VERIFY_VERSION beat-verify/2 -> /3. Channel behaviour is unchanged (corruption is still applied only on a literal match);
a beat that is never applied stays pending, the channel stays armed, and the plant is dropped at call end (`dropped_unrealised`), so no coverage is awarded.
Generation-flow effect: a pending confusion beat keeps cueing the caller until it lands or the call ends (previously it was marked done on the first digit).
Changed test: `tests/unit/test_v3.py::test_verify_beats` (the old assertion encoded the defect). New KATs: `tests/gate_kats/test_stt_confusion_application.py`.

**Re-score (code only, stored runs):** `scripts/rescore_plant_realisation.py`; result in docs/STATUS_2026-12-02.md and `docs/cost/..`-free (see the report).
Not changed: frozen runs, criteria, stored traces. Merge: screen/stage1 (amendments 23-25) merged into dev/api-engine.
