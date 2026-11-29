# Candidate interface `llm-interface/v1` and benchmark artifact formats

## What a candidate receives at a checkpoint

| Part | Source | Notes |
|---|---|---|
| System prompt | `Trace.agent_system_prompt` (the deployer prompt the reference agent had) | Persona, call context (date/time, direction, CRM screen-pop), workflow, policies, speaking rules, runtime-event conventions |
| Tools | Tool registry JSON schemas for the scenario | Neutral `{name, description, parameters}`; adapters translate per provider |
| Messages | `zen.checkpoints.interface.render()` over **agent-visible** events up to the boundary | Full history, never truncated |

Rendering rules (`render`):

| Event | Rendered as |
|---|---|
| `stt_final` | `user` message with the transcript **as recognised** (errors included) |
| `agent_generated` | `assistant` message with the **raw** generated text (what the model produced, not what was heard) |
| `tool_call` | appended to the preceding assistant message's `tool_calls` |
| `tool_result` / `tool_error` | `tool` message, JSON `{"result": …}` or `{"error": {code, message, http_status?}}` |
| `tool_pending` | `tool` message `{"status": "pending", "elapsed_ms": …}`; the eventual result arrives later as `user` `<runtime_event type="tool_result_late" …>{json}</runtime_event>` |
| `tts_interrupted` | `user` `<runtime_event type="agent_interrupted" delivered_text="…"/>` (the model knows what it generated and learns what was heard) |
| `no_input` | `user` `<runtime_event type="no_input" duration_ms="…"/>` |
| everything else | not rendered (`customer_speech`, background speech, partials, VAD, playback, customer state are never visible) |

Recognition confidence is not passed (as in most deployed stacks). STT partials are harness-only, so a
wrong partial followed by a correct final is **not** an LLM robustness opportunity.

If production Zen exposes these events differently, change `render()` and bump the interface version.
Every runner (ours, and the Zen Harness export) uses the same function, so all candidates get identical bytes.

## Artifacts

* `data/datasets/<name>/` — `configs.jsonl`, `attempts.jsonl`, `traces/{raw,validated,rejected}.jsonl`,
  `validation_reports.jsonl`, `checkpoints.jsonl`, `boundary_log.jsonl` (every decision boundary, kept or not,
  with accepted/rejected/unsupported variant decisions), `audits.jsonl`, `ledger.jsonl`, `coverage.{json,sqlite}`.
* `data/benchmark_versions/<version>/` (immutable):
  * `checkpoints_public.jsonl` — schema `zen-checkpoint/1`: `{checkpoint_id, language, domain, execution_scope,
    max_rollout_steps, candidate_input}`. **Contains no hidden data.**
  * `checkpoints_full.jsonl` — full `Checkpoint`: adds `parent_trace_id`, `family_id`, `boundary_event_id`,
    `sandbox_snapshot`, `fault_plan_remaining`, and `hidden` (reference continuation, assertions, applicable /
    rejected / unsupported variant ids, evidence ids, triggers, rubric versions). Evaluator-only.
  * `traces_private.jsonl`, `splits.json`, `manifest.json` (hashes, provenance, provisional flag).
* `zen export-harness` → `zen-harness-turn/1`: `{zen_prompt, model_visible_tools[{name,description,input_schema}],
  messages[]}` — exactly what Zen Harness `GeminiAgentAdapter.generate_turn` consumes.

## Execution scopes

* `single_response` — one call; tool calls are recorded and judged on their arguments but **not executed**.
* `tool_rollout` — up to `max_rollout_steps` model turns; each tool call is executed against the sandbox restored
  from the checkpoint snapshot (with the remaining configured faults), and real results are fed back. No customer
  turns are ever fabricated.
