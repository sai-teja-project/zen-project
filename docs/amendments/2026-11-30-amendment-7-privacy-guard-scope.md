# Amendment 7 (2026-11-30, owner): privacy-guard scope (privacy-guard/2) and GOLD-T2 budget handling

## Why
GOLD-T2 call P2001-001: the agent model (Neon) wrote a 7-word phrase at agent turn 1 that also appears in 4 production records.
privacy-guard/1 checked every message, so it refused the next caller request (the caller prompt carries the call so far), and the call
failed as an engine failure. We injected no production text: the agent system prompt and all injected material were clean. The rescan
of GOLD-T1b found no such phrase.

The owner said the work is authorised and asked for no further privacy blocking of this kind.

## Change
- **privacy-guard/2:** the send-time guard checks only the material we inject: system prompts (deployer prompt, guidance, records on
  screen) and tool schemas. Call content the models write during the run (turns, STT text, sandbox results) is no longer blocked. A
  guard-level match in it is logged as a `privacy_note` event, with counts only. `ZEN_PRIVACY_GUARD_SCOPE=all` restores
  privacy-guard/1.
- **projection/3:** the cost per call is spend divided by the number of **completed** calls. A call that fails instantly no longer
  counts as a cheap call. GOLD-T2's projection after 2 calls ($2.76) was wrong for this reason; the real cost per completed call is
  about $0.44.
- **GOLD-T2 budget (owner: "continue"):** the run resumes from P2001-001 under the approved $5.00 hard cap. The cap is not raised. The
  resume projection is off (`ZEN_PROJECT_RESUME=0`), and the hard governor stops the run when the cap is reached, expected after about
  10 of the 12 calls. Calls that do not run are reported as not run.
- **Earlier attempts are kept:** P2001-001 attempt 1, refused by the guard, and the partial P2001-002 start, stopped by the operator,
  stay in the ledger and the event stream. The resumed calls are new attempts.
- **Cap raised (owner, 2026-11-30):** the GOLD-T2 cap is now **$6.00 total**, so that all 12 calls run. Everything else is unchanged.
  The running resume had read the $5.00 cap at start, so it was stopped at 10:00:42 and restarted from P2001-001 with the new cap.
  P2001-001 attempt 2, interrupted after about 45 s, stays in the ledger as its own attempt. Spend before the restart: $0.513.
