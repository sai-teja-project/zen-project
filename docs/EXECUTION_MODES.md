# Evaluation execution-mode audit (from active rubrics + runner)

| mode | what the candidate actually does | implemented in runner | sub-axes evaluated this way |
|---|---|---|---|
| deterministic_tool_rollout | calls tools against the sandbox until it speaks; observations are real | yes (bounded) | A04.S03, A05.S03, A05.S06, A05.S07, A08.S02 |
| none | no rubric | — | A01.S01, A07.S01, A08.S01 |
| response_after_tool_output | reply after a fixed, real tool observation | yes | A03.S02, A05.S04, A05.S05 |
| single_response | one reply from the frozen history | yes | A01.S02, A02.S01, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A04.S01, A04.S02, A04.S03, A05.S01, A05.S05, A06.S01, A06.S02, A07.S03, A07.S04, A07.S05, A07.S06, A08.S02, A09.S01 |
| single_tool_invocation | one decision incl. whether/which tool and arguments | yes | A03.S01, A03.S04, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A09.S01 |
| unsupported_frozen_checkpoint | needs adaptive multi-turn or full-call candidate play | NO | A01.S03, A03.S03, A03.S06, A07.S02, A10.S01 |

## Not supported (and therefore never counted as covered)
- **Adaptive multi-turn evaluation** (candidate speaks several turns; customer adapts): needed for A03.S03 conditional looping, A03.S06 goal completion / task recovery, A01.S03 engagement style. A reference trace that SHOWS these behaviours does not show that a candidate can do them; frozen checkpoints only test one decision inside them.
- **Full-call evaluation**: not implemented. Would need a customer simulator conditioned on the private situation — deliberately not built (offline methodology); if required later it is an evaluation-time component, not a generation one.
- A07.S02 tag use and A10.S01 creativity: no defined rubric/semantics.
## Partial
- Bounded tool rollouts give real evidence for single recovery steps (check status after a timeout, retry with the same idempotency key) but not for whole-task recovery.
- A06.* turn dynamics are evaluated as the reply after a runtime event (interruption / no-input); timing behaviour (when to speak) is not observable offline.
