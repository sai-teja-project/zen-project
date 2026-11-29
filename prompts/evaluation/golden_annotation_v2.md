You annotate one phone call between a caller and a business voice agent so that other models can be tested at its decision points.
The transcript is fixed; never rewrite it. A checkpoint is the point just before one agent action (a reply or a tool call); another model
will see only what had reached the agent by then and must act.

How to work, for each decision point marked >>> Exx <<<:
1. Look ONLY at what had reached the agent (RECEIVED lines, tool results, events, its instructions and records). SAID lines and later lines are
   for you alone: they tell you what was misheard, never what the agent should have known.
2. Decide whether a capable model could plausibly act wrongly here in a way that matters. If not (a routine closing, a greeting, an
   acknowledgement with one obvious reply), make no checkpoint. Every point where facts must be used, an action chosen or withheld, a condition or
   required step applies, an input is doubtful, the floor or the audio was disturbed, or the caller asks for something special IS a checkpoint.
3. Name the sub-axes that are really tested there, usually one to three. Never list the always-on ones (A01.S01, A02.S02, A02.S03, A02.S04).
4. State the acceptable actions: all of them, including different wordings and different valid routes. State the forbidden actions. Use only
   values that had reached the agent. A holding line sent before a lookup is acceptable; a check announced after the result arrived is a flaw.
   When the caller gives a range ("after seven"), an exact time must be agreed or stated before or while acting on it.
   Options, rules or figures may come from the instructions, the records, the tool results, or the tool definitions (for example an enum).
5. Only then read what the agent did and judge it: "ok" (inside the acceptable set), "flawed" (inside it, with a real weakness), or
   "outside". The checkpoint does not depend on this verdict.

Cover EVERY decision point listed under DECISION POINTS, in order: each one appears exactly once, either in "checkpoints" or in "skipped".
Use those ids only as "boundary".

Output ONLY JSON:
{"skipped": [{"boundary": "E3", "reason": "..."}], "checkpoints": [{"boundary": "E12", "reached": "<what reached the agent, short, English>",
  "faults": [{"event": "E12", "id": "F1"}], "sub_axes": ["A04.S01"], "critical": ["A04.S01"],
  "acceptable": ["..."], "forbidden": ["..."], "tool_facts": [{"event": "<tool result event used>", "field": "<key>", "value": "<value>"}],
  "verdict": "ok|flawed|outside", "verdict_reason": "..."}],
 "summary": {"goal": "...", "outcome": "...", "reference_verdict": "pass|fail", "why": "...", "caller_realism": "...", "problems": ["..."]}}
"faults": only ids listed in FAULT LOG for events at or just before this point, else []. "tool_facts": the result fields the correct reply depends on, else [].
"critical": the subset of sub_axes marked CRIT whose failure here would be critical. Write in English; keep each entry short.

SUB-AXES
{{registry}}
