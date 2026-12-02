# Amendment 21 (2026-12-01): caller-drift-guard/2, screening profiles and pool (Track B; NOT committed - only Track A commits)

Owner: "Fix the caller check 'answer the question first' (17 of 26 rejected attempts) at its source, with KATs"; stage 1 screening on
the existing engine with parallel generation.

## caller-drift-guard/2 (changes generated content)
v1 fired when the agent line held "?" plus any of booking / number / id / please-tell and the reply had no digit. Replay on GOLD-T5
(118 caller turns, no model call): 17 fires, 15 of them with NO value noun in the agent line and 2 with the noun but no request.
v2 fires only when one sentence both requests and names a number or id, and the reply gives no value, is not a question and does not
hold or decline. Same replay: 0 fires (the agent asked for a value once in 118 turns and got it). It is near-disabled; a caller that
really ignores a request for an id is now caught only in that narrow case. KATs: tests/gate_kats/test_caller_guard.py (invented lines).
Retry rate before/after is reported by screen_report.py (before: 17 of 134 caller requests).

## Screening only (nothing adopted)
- configs/providers/screening.yaml: `screen-*` profiles (thinking minimal/low/medium/dynamic for Gemini; Sonnet effort low; gpt-oss
  via the new `vertex_maas` adapter). MINIMAL thinking is opt-in per profile ("off" = the lowest level Gemini 3+ offers).
  Dynamic = HIGH when the request follows a tool result or the caller's latest turn holds a digit or an action word, else LOW
  (pre-registered here, before any run).
- v2_run.py: ZEN_CALLER_PROFILE / ZEN_AGENT_PROFILE swap one role; ZEN_CANARY_FILE and ZEN_DRIFT_FILE reuse a model check and a
  passing drift check of the same adjudicator version (otherwise refused). The tightener is never swapped.
- Pool (scripts/screen_stage1.py): one process per call, shared governor budget with in-flight reservation and a pool-level
  projection stop, provider limits, infrastructure failures retried once under a new id and never counted against a setting.
- gpt-oss canary re-run PASSED (A8).
Cut from the grid and why: see GRID.json (Opus agent barred in code; Sonnet agent blocked by family separation; carbon costlier;
hydrogen caller/judge only; DeepSeek, GLM, MiniMax held).

## Owner decision (2026-12-01): approved as is for screening; known gap recorded
Evidence: all 17 stored GOLD-T5 rejections were labelled by reading them; none was a genuine violation (the agent never asked for a
number or id: greetings, confirmations, "anything else?", choices; every caller answered, asked a clarifying question or held). v1 fired
on all 17, v2 on none. On 7 constructed genuine violations (a request for a number or id answered with something else) v2 fires on 7,
v1 on 5 (v1 missed a Tamil id word and a request without a question mark).

**Known gap:** v2 covers requests for NUMBERS and IDS only. An ignored request for a NAME, a DATE or a SLOT choice is not caught (v1 fired on
name words, but also on correct answers, since a name has no digits).

**Required before the slice pilot traces (GOLD-T6-pilot), not before screening:** check the caller's reply against the caller's own
facts (name, date, slot) for those requests. KATs required: an ignored date request fires; a correct name answer is silent; a clarifying
question is silent. Screening runs with v2 as is.
