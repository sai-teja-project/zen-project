# Zen Harness — integration assessment (read-only)

Inspected: `~/Documents/Sai_Teja/zen-agent-harness` at commit `7bb844e`. Only code was read.
Its `datasets/`, `dispatch/` and `.zen/` hold real customer calls (PII); nothing there was opened,
and nothing in this engine reads from them.

## What the harness actually is

A governed pipeline that turns **recorded** enterprise voice calls into human-reviewed
**golden training conversations** (`trace_fetch → prepare_packets → agent_audit → refine → verify →
repair → trajectory_gate → …`, `src/zen_agent/factory_worker.py`), plus a newer synthetic
acquisition path (`src/zen_agent/engine/`). It is a **training-data** system. It is not a
benchmark runner.

## Component findings

| Question | Implementation | Interface | Limitations for frozen-checkpoint benchmarking |
|---|---|---|---|
| System prompt | `CanonicalExecutor.build_zen_prompt` (`engine/executor.py:131`) | Text built from a workflow spec: domain, workflow id, business rules, tool names, language, `SOURCE_BOUND_FACTS_POLICY`, script policy | Tied to its own workflow spec format. A checkpoint must carry its own prompt verbatim |
| Messages | `CanonicalExecutor._visible` (`executor.py:292`) | `{role: user/assistant/tool, content, tool_calls?[{id,name,arguments,thought_signature?}], tool_call_id?, name?}`. Tool content is a JSON **string** | Only three roles. No representation for runtime events |
| Candidate API call | `phase8/gemini.py: GeminiAgentAdapter.generate_turn(zen_prompt, tools, messages) -> AgentTurn(speech, tool_calls)` | Native Gemini `generateContent` with function calling; keeps `thoughtSignature` | **Gemini only.** No OpenAI/Anthropic candidate adapter. `claude_adapter.py` is a Claude Code CLI *structured-JSON* transport for pipeline roles, not a tool-calling candidate |
| Tool schemas | Workflow spec `model_visible_tools[]` with `{name, description, input_schema}` (JSON Schema); `zen_tool_to_gemini_function_declaration` | JSON Schema under `input_schema` | Our registry uses `parameters`; the adapter maps it to `input_schema` |
| Tool results | `EnvironmentHandler.execute_tool` (`synthetic/environment.py`): stateful, but **hand-coded per workflow** (collections, fraud, card, refund, …) | `role: tool` message, JSON string content | No fault injection (timeouts, before/after commit), no idempotency, no snapshot/restore API |
| History / state | `_Ledger` inside `execute()`; `WorkflowStateMachine` gates tools | Live loop: user simulator ↔ assistant author, ≤12 turns | A **live multi-agent loop** (user simulator LLM + assistant LLM). That is the mode we are deliberately not using |
| Voice events | `engine/speech.py: SpokenTurn` keeps `clean_spoken_text → script_realized_text → asr_text`; only `asr_text` is model-visible. `synth/channel.py` defines STT error *mechanisms* (VALUE/MEANING/STRUCTURE/PHANTOM/IDENTITY) | Good STT separation, plus a witness of the edits | **No barge-in, truncation, silence, no-input or tool-latency events reach the model.** `rg` finds interruption only in docs, test specs and the error-class description |
| STT exposure | `asr_text` as the user `content` | plain text | Partial hypotheses aren't modelled |
| Response parsing | `GeminiAgentAdapter` → speech + `ToolCall`s; rejects model-generated tool results | `AgentTurn` | Fine. Reusable idea |
| Evaluators | `trace_evaluator.py` (10 telephony metrics, regex), `turn_format.py` (native-script checks: Unicode blocks + romanised markers), `engine/quality.py`, LLM judge via `qa_audit_cli` | Per-trace scorecards | Score whole traces, not checkpoint × variant. CLAUDE.md records that the judge bypasses cost tracking and that its independence is unsettled |
| "Adversarial tests" | `adversarial_test_runner*.py` | Script that tries to break the harness's own state machine (e.g. mutate `final_class`, coverage without a trace) | Integrity tests of the **pipeline**, not OWASP/LLM-security tests of a candidate model |
| Coverage | `engine/coverage.py` — read-only query over admitted opportunities; `engine/opportunity.py` refuses self-certified variants | Opportunity = observed evidence | Philosophy matches ours (validated, not planned, coverage), but it's coupled to its admission and quality services |
| Cost | `api_ledger.py`, `observability.py` | per-call rows | CLAUDE.md: `cost_usd` column is never written; cost must be derived from tokens |

## Responsibility split (decided)

* **Zen_Eval_Data_Engine** builds the benchmark offline: registries, sampling, single-pass
  generation, validation, sandbox replay, checkpoint extraction, assertions, coverage, freezing.
  It also ships a **minimal standalone runner** (`zen evaluate`), because the harness has no
  multi-provider, checkpoint-oriented candidate executor and no fault-injecting sandbox.
* **Zen Harness** can consume our exports through a thin adapter (`zen.export.harness`), which
  emits each checkpoint as `{zen_prompt, model_visible_tools[{name,description,input_schema}],
  messages[]}` in exactly the shape `GeminiAgentAdapter.generate_turn` accepts. Nothing in this
  repo imports the harness, and the harness is not modified.

## Interface gap the adapter must handle

The harness message model has no runtime events. Our candidate interface (`llm-interface/v1`) puts
barge-in, no-input and tool-latency events into the conversation as **user-role runtime notes**
with a fixed, documented syntax (see `docs/CANDIDATE_INTERFACE.md`). The harness export uses the
same rendering, so both runners give the candidate the same bytes. If production Zen passes these
events differently, `llm-interface/v1` is the one place to change, and the version string pins it.
