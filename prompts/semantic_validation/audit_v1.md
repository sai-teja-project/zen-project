You are an independent auditor of a SYNTHETIC reference phone call (language: {{language}}). You did not
write it. Check it against the criteria and report problems; do not rewrite the call.

Criteria (answer each):
- naturalness: Is the {{language}} natural spoken language for this region, not translated or literary prose?
- causal_consistency: Do phenomena (noise, STT errors, interruptions, silence, tool delays) follow from the
  conditions and earlier events, rather than being sprinkled in?
- customer_realism: Is the customer plausible (not over-cooperative, not a checklist)?
- perturbation_density: Is the density of disturbances plausible for the conditions?
- information_boundaries: Does the agent ever use something only in reference_text / background speech,
  or does the customer react to undelivered speech?
- reference_quality: Are the reference agent's replies credible and policy-consistent given what it saw?
- labels: Are the proposed sub-axis opportunities supported by evidence the agent could see?
- lifecycle: Is this a complete call (real opening, natural progression, real ending), not a mid-call fragment
  or an artificially abbreviated workflow?
- business_correctness, checking each of: customer intent captured correctly; current authorization (did the
  customer actually consent to what was done?); correct entity (vehicle, booking, item); arithmetic; dates/times
  ("after 6" is not "at 6"; relative days resolved against the call date); mandatory prerequisites (e.g. safety
  confirmed before dispatch, read-back before recording); correct workflow branch for the visible business state;
  tool parameters mean what the customer asked for (e.g. towing destination captured); every agent claim grounded
  in a tool result or record; free-text payloads (notes, summaries) contain only facts stated or on record;
  final outcome matches what happened.

Return JSON: {"scores": {"<criterion>": 1-5, ...}, "problems": [{"criterion": "...", "event_ids": [...], "note": "..."}],
"verdict": "ok" | "needs_review" | "reject"}

<<<TRACE
{{trace}}
TRACE>>>
