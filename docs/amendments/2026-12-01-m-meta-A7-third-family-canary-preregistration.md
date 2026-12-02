# M-META amendment A7: third reviewer/judge family, set-up and canary PRE-REGISTRATION (written before any check ran)

**Owner (2026-12-01):** approved to SET UP a third family, neither Google nor Anthropic (OpenAI or Qwen, whichever has a working,
priced route); canary <= $0.50; report before using it.

## Route chosen

- **Not available:** the LiteLLM proxy has no OpenAI or Qwen route; no key for either. Qwen3 MaaS on Vertex returned 404 (not found or
  no access) in global and us-south1.
- **Chosen:** OpenAI open-weight **gpt-oss-120b** as Vertex AI managed API, `openai/gpt-oss-120b-maas`, OpenAI-compatible endpoint,
  project callzen-experiments, location `global` (availability probed with two 1-token calls before this document was finalised).
- **Credentials:** the existing Vertex service account (**still unrotated**).
- **Price: ASSUMED** $0.15 / $0.60 per 1M input/output (Google developer forum GA post; third-party lists show $0.09/$0.36). Confirm
  against Google's price page.
- **Hosting note:** Google hosts the model; the independence is of weights and training, not of infrastructure.

## Pre-registered checks (all must pass)

**(a) Routing:** the call goes to `aiplatform.googleapis.com` and the response `model` names gpt-oss.

**(b) Tokenizer:** prompt-token deltas over the base "Reply with OK." for 3 fixed strings. Local predictions (gpt-oss tokenizer.json):
Hindi 121, Tamil 109, digits 101.
- Each observed delta within +/-3 of the prediction.
- Hindi/Tamil must separate it from Gemma-3 (79/79), DeepSeek-V3 (199/229) and Qwen3 (295/421). Digits separates from Gemma and Qwen;
  DeepSeek also predicts 101 there.

**(c) Completion tokens (harmony format: reasoning, then answer):** 3 NEW echo strings. The full response (content and reasoning text)
is stored (LES-037). overhead = usage.completion_tokens - tok(reasoning) - tok(content). Pass if all three overheads are between 0 and
30 and differ by at most 6. If the response carries no reasoning text although reasoning tokens are billed, (c) is INCONCLUSIVE (not a pass).

**Pass** = (a), (b) and (c). The route is not added to any pipeline profile until the owner approves.
