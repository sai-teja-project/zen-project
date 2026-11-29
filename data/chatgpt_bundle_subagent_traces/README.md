# What this is

16 synthetic automotive customer-service phone calls in Hindi, Tamil, Telugu, Kannada, Malayalam and Marathi, written as
event traces for an LLM voice-agent benchmark (ZenVoice-Bench). Generated 17 Nov 2026 by fresh Claude Sonnet subagents
that saw only the generation prompt. Not production calls; no real customer data.

Same 8 call configurations (8 business scenarios), two prompt versions:
- v2: baseline prompt.
- v3: adds native-annotator register corrections, prospective grounding rules (agent may only state days/times/IDs it
  has actually seen), principles from real calls, and speech-to-text written entirely in each language's own script.

How to read a trace (traces.md):
- customer_speech = what the customer really said (the agent never sees this).
- stt_final = what speech-to-text delivered to the agent (may contain recognition errors, listed under stt_errors).
- agent_generated = what the agent said. tool_call / tool_result = backend actions, replayed in a deterministic sandbox.
- barge_in / tts_interrupted = the customer cut the agent off (delivered vs not-heard text); no_input = silence.
- Validation: deterministic checks of structure, information boundaries, tool replay, call lifecycle and grounding.
  Results: v2 6/8 accepted, v3 6/8 accepted. Rejection reasons are listed under each trace.

traces.jsonl holds the same data machine-readably (one call per line).
