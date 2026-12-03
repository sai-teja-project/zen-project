# 22. VM inventory 2026-12-03 (models, routes, compute, services, data)

Owner request: inventory of everything the engine can use, for the Pareto screening. ₹0 except canaries; **canary spend < $0.02 in total** (cap $0.50). No generation, no engine code change. Counts and IDs only; no keys, no conversation text. Evidence: `docs/inventory/*.json` (committed) and `~/zen_experiments/vm-inventory/`. Prices are labelled **measured** (provider/proxy cost header or list price read) or **ASSUMED**.

## 1. Models and routes

### 1.1 LiteLLM proxy aliases (model-list endpoint, 12 aliases; 11 chat aliases canaried today, ≈ $0.0018)
Routing = the proxy's own response headers (`x-litellm-model-api-base`, model group, deployment id). Our virtual key may only call `llm_api_routes`, so `/model/info` (prices, context windows, files_settings, rate limits) is **not readable**: those fields are unknown from the proxy side.

| Alias | Resolved to (2026-12-03) | Route | Verdict |
|---|---|---|---|
| claude-sonnet-anthropic | claude-sonnet-anthropic, deployment 20b3efef… | api.anthropic.com | **verified** (matches the pinned deployment id) |
| claude-opus-anthropic | claude-opus-anthropic, deployment 8dd9a69c… | api.anthropic.com | verified; used only through engine-claude-opus profiles (hygiene) |
| claude-fable-anthropic | claude-fable-anthropic, deployment 3c546e80… | api.anthropic.com | resolves correctly; **blocked by project policy** (BLOCKED_RE: every Fable alias) |
| **claude-sonnet-5** | **gemini-3.6-flash** | Vertex global (deployment 22c2dd89…) | **MISLABELLED: serves Gemini** |
| **deepseek-v4-flash-fireworks** | **gemini-3.6-flash** | Vertex global (same deployment) | **MISLABELLED (the DeepSeek → Gemini incident, still present)** |
| **glm-5p3-flash-fireworks** | **gemini-3.6-flash** | Vertex global (same deployment) | **MISLABELLED** |
| **minimax-m3-fireworks** | **gemini-3.6-flash** | Vertex global (same deployment) | **MISLABELLED** |
| gemini-3.7-flash | **gemini-3.6-flash** (alias says 3.7; the repo recorded 3.8 on 2026-11-18) | Vertex global | resolves to a Gemini, but **not the version named**; the served version has changed over time |
| deepseek-v4.1-flash-or | deepseek-v4.1-flash-or | openrouter.ai (upstream provider not exposed) | identity fingerprint matched DeepSeek (2026-12-01 tokenizer deltas), but canary/1 failed its reasoning check (1,867 reasoning tokens for a one-word answer) and the model is on hold |
| deepseek-v4-flash-isoquant | deepseek-v4-flash-isoquant | api.isoquant.ai (third-party gateway; same deployment id as smart-router) | **identity unverified**, cost header 0.0, hygiene BLOCKED |
| smart-router | smart-router | api.isoquant.ai | hygiene BLOCKED ("never") |
| text-embedding-model | not canaried (embeddings) | | allowed |

Raw: `docs/inventory/proxy_canary.json`.

### 1.2 Direct provider access outside the proxy
Only one credential outside the proxy: the **Vertex service account** (`GOOGLE_APPLICATION_CREDENTIALS`, project callzen-experiments; key **unrotated**, never printed). No `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` or `GEMINI_API_KEY` is set in this shell. Reachability was tested with a 16–512-token call each (status only).

| Model (Vertex) | Region | Reachable | Canary / fingerprint | Notes |
|---|---|---|---|---|
| gemini-4-neon (**agent and tightener today**) | global | yes | **passed 2026-12-03** (family, route, reasoning reported); cache hit measured (2,211 of 4,268 prompt tokens) | price ASSUMED $0.75 / $3.75 |
| gemini-4-hydrogen | global | yes | **passed 2026-12-03**; cache hit measured | same assumed price |
| gemini-4-carbon | global | yes | canary/1 **failed**: "reasoning tokens not reported" (answered, 0 thinking) | assumed $2 / $12 |
| gemini-3.8-flash | global | yes | **passed 2026-12-03**; cache probe not completed (budget) | assumed $0.75 / $3.75 |
| gemini-3.5-flash-lite | global | yes | **passed 2026-12-03** | assumed $0.25 / $1.50 |
| gemini-4-argon, gemini-3.1-flash-lite, gemini-3.5-flash, gemini-3.7-flash, gemini-3.6-flash | global | **yes** (one-word call answered) | **no canary/1 run** (reachability only); price unknown / assumed | argon and 3.1-flash-lite are new candidates not used before |
| gemma-4-26b-a4b-it-maas | global (MaaS) | yes | no canary; repo marks Gemma NO_TOOLS until a native tool test | open model, per-token price unknown |
| gpt-oss-120b-maas (OpenAI family) | us-central1 | yes | **passed 2026-12-01 (A8)**; screening caller only | assumed $0.15 / $0.60 |
| **deepseek-v4.1-flash-maas** and -1017-maas | global only | **yes** | **none** | a DeepSeek route that does **not** pass through the proxy; us-central1 refuses it |
| glm-5.2-maas (Z.ai) | global | yes | none | |
| llama-4-maverick-17b-128e-instruct-maas (Meta) | us-east5 | yes | none | |
| Claude on Vertex (haiku-5-5, sonnet-5-5) | global, us-east5 | **no (404, not enabled for this project)** | n/a | listed in the catalogue but not callable |
| Qwen3.x, Mistral (several ids tried), GLM 5.3 | global / us-central1 | **no (404 for the ids tried; id spelling not exhaustively explored)** | n/a | the catalogue lists qwen3-6, mistral-large-3 etc. |
| Sarvam | n/a | **not in the Vertex catalogue** | n/a | |

Raw: `vertex_canary.json`, `vertex_reach.json`, `vertex_reach2.json`, `vertex_gemini_reach.json`, `vertex_gemini_list.json` (the 60+ Gemini/Gemma ids the catalogue lists).

### 1.3 Capabilities per model
Not recorded anywhere I could read and not exposed by the proxy key, so left as **unknown, not guessed**: context windows, Batch API and `files_settings`, observed rate limits (the profiles set concurrency 4 and 3 retries; I found no recorded 429 history). Known: tool calling is in use with Gemini 4 Neon (agent); Opus and Sonnet-as-caller use no tools; Gemma is marked NO_TOOLS; others untested. Thinking controls: Gemini `thinking_level` LOW/MEDIUM/HIGH on the Vertex profiles (works, reasoning tokens reported); Sonnet `reasoning_off` is accepted but does not stop thinking (probe 2026-11-26), only effort `low` reduces it; DeepSeek via OpenRouter reasons by default. Caching: Opus cached route **measured** (wave 1, Anthropic protocol), Sonnet `prompt_caching: true`, Gemini 4 Neon/Hydrogen implicit cache **measured**; everything else unknown.

### 1.4 Families and a second judge family
Covered: Anthropic, Google (Gemini 3.x/4, Gemma 4), OpenAI (gpt-oss), DeepSeek, Meta (Llama 4), Z.ai (GLM 5.2). Not reachable: Qwen, Mistral (ids tried), Sarvam. **Second judge family candidates** (must not be Anthropic if Opus is the generator-adjacent role, and never Gemini for Gemini agent turns): DeepSeek V4.1 Flash via Vertex MaaS (best: no proxy substitution risk), then GLM 5.2, Llama 4 Maverick; gpt-oss-120b is canary-passed but only as a screening caller. None has passed the drift check (recall/specificity ≥ 0.90), so none is usable as a judge yet.

## 2. Local compute
16 vCPU, 62 GB RAM (about 17 GB available at the time of check), disk 582 GB with **103 GB free (83% used)**. **No GPU** (`nvidia-smi` cannot reach a driver). No vLLM, TGI, Ollama or llama.cpp installed or running; no torch or transformers in the project venv. Consequence: no local model can serve a caller or agent at useful speed; a CPU-only 7–8B 4-bit model would manage single-digit to low-tens of tokens per second (an estimate, not measured), and a caller call carries about 36k input tokens, so CPU prefill makes it impractical. Marginal API cost would be ₹0 but turnaround would be hours per batch. Not recommended.

## 3. Services and data
**tmux sessions:** claude, diag-tunnel, monitor-serve, screen-view, slice-view, viewer, zen (7 windows), zen-fixes, zen-t5. **Listening ports:** 80, 22, 5001, 5005, 8765, 9005 (all interfaces; 5001, 5005, 9005 not identified in this pass), 8787–8790 (loopback; 8790 = monitor). Tunnel: cloudflared via diag-tunnel (public viewer base URL in the handoff index). **Disk:** `~/zen_experiments` 1.2 GB, `~/zen_backups` 3.1 GB.

**Production data (`~/zen_private_prod`, mode 700, 90 files, 131 MB; counts only; raw conversations stay there):**
| Item | Count |
|---|---|
| Unique calls in the REF-2 pool (after removing 1,207 duplicates and 46 empty) | 8,172 |
| by language | hi 4,925 · en/unknown 2,521 · other Indic 399 · ta 307 · mr 20 |
| hi / automotive | 240 |
| ta / automotive | **4** (ta REF-2 stays report-only) |
| ta / real_estate | 283 (only large Tamil slice) |
| Team-annotated good calls (`balanced_good_calls`) | 4,737 (agent-annotated sets: 849 + 358 auto labels + 318 'good') |
| Multilingual sample (`multilingual_calls`) | 701: ta 200 · mr 200 · kn 158 · te 121 · ml 22 |
| Call labels (`call_labels_v1`) | 2,820 (automotive 125, other 393, unknown 2,302) |
| Aggregates in the repo (`registries/empirical`, sanitised) | 6 files |
| Colloquial register (native-annotator corrections, sanitised) | 15,326 corrections, 9 domains (skill doc) |
Privacy: raw files only in `~/zen_private_prod` (mode 700); only aggregates are in the repo; the Vertex SA key sits in `~/zen_private_prod/keys` (unrotated).

**Other tools:** `mongosh`, `psql` and `redis-cli` are installed and a `.mongo.env` exists in the private folder: **a production database may be reachable; not queried, not tested** (policy: do not query; the harness repo is read-only and holds customer PII). `ffmpeg` and `sox` are installed; **no local ASR/TTS package**. The Vertex catalogue lists speech models (gemini-3.8-flash-tts, gemini-3.5-transcribe, chirp-2, whisper-large, live models), untested. **GitHub:** no credentials on the VM (no `gh` login; the export push still needs the owner's token).

## 4. Summary
### 4.1 Candidate models per role, with ₹ per call for that role
Basis: token counts per call measured on the 10 Control calls of equiv-b2 (`per_call_tokens_control.json`: caller 36.4k in / 1.2k out over 10.3 requests; agent 80.3k in with 38.7k cached / 5.8k out over 16.3 requests; audit 3.7k/0.5k; adjudication 0.9 requests; planner 0.6k/0.2k) × the price shown; ₹ = $ × 96; same token counts assumed for every candidate, which is **optimistic for weaker models** (more retries, longer thinking). It is a cost screen, not a quality claim; **no candidate other than today's has any equivalence evidence**.

| Role | Candidate | ₹ per call (role) | Verification / blocker |
|---|---|---|---|
| caller | Opus 5.5 via proxy (uncached route, GOLD today) | 7.8 | route measured in wave 1; ₹ here ASSUMES 80% of input read from cache (cache writes not included): see section 19 for measured |
| caller | Opus 5.5 cached route (engine-claude-opus-cached) | 7.8 | route measured in wave 1; ₹ here ASSUMES 80% of input read from cache (cache writes not included): see section 19 for measured |
| caller | Sonnet (proxy claude-sonnet-anthropic) | 8.2 | list price; routing verified api.anthropic.com 2026-12-03 (canary) |
| caller | Gemini 4 Neon / Hydrogen (Vertex direct) | 3.1 | price ASSUMED; canary pass 2026-12-03; cache hit measured |
| caller | Gemini 3.5 Flash-Lite (Vertex direct) | 1.0 | price ASSUMED; canary pass 2026-12-03 |
| caller | gpt-oss-120b (Vertex MaaS us-central1) | 0.6 | price ASSUMED; A8 canary pass 2026-12-01; screening caller only |
| caller | DeepSeek V4.1 Flash (Vertex MaaS global, direct) | 0.5 | price ASSUMED (OpenRouter figure); reachable 2026-12-03; NO fingerprint canary yet |
| caller | Llama 4 Maverick (Vertex MaaS us-east5) | 1.4 | price UNKNOWN (placeholder); reachable 2026-12-03; no canary |
| agent | Gemini 4 Neon HIGH (GOLD today) | 7.9 | price ASSUMED; canary pass; thinking HIGH measured |
| agent | Gemini 4 Hydrogen / 3.8 Flash (Vertex) | 7.9 | price ASSUMED; canary pass |
| agent | Gemini 3.5 Flash-Lite (Vertex) | 2.8 | price ASSUMED; canary pass; tool calling not tested here |
| agent | Sonnet (proxy) | 13.9 | list price; same family as judges (blocked by family rule if Opus judges) |
| tightener | Gemini 4 Neon LOW (GOLD today) | 0.2 | price ASSUMED |
| tightener | Gemini 3.5 Flash-Lite | 0.1 | price ASSUMED; canary pass |
| auditor / blocking audit | Opus 5.5 (GOLD today) | 2.9 | price list/assumed; see canary table |
| auditor / blocking audit | Sonnet | 1.2 | price list/assumed; see canary table |
| auditor / blocking audit | Gemini 4 Hydrogen (judge model; same family as agent: blocked by family rule while the agent is Gemini) | 0.4 | price list/assumed; see canary table |
| adjudicator (3 votes) | Opus 5.5 (GOLD today) | 3.0 | price list/assumed; see canary table |
| adjudicator (3 votes) | Sonnet first, Opus on disagreement | 1.2 | price list/assumed; see canary table |
| planner | Sonnet low (GOLD today) | 0.3 | price list/assumed; see canary table |
| planner | Gemini 3.5 Flash-Lite | 0.0 | price list/assumed; see canary table |

Today's Control total in this table: caller 20.4 + agent 7.9 + tightener 0.2 + audit 2.9 + adjudication 3.0 + planner 0.3 ≈ ₹35 per call before drift check, retries and failed attempts (measured: ₹40.9 per spotless trace in stage 1). The caller is ~60% of it.

### 4.2 What is missing, with one recommendation each
1. **A canary-passed cheap third family.** Run canary/1 plus the tokenizer fingerprint on **DeepSeek V4.1 Flash via Vertex MaaS** (it bypasses the proxy that mislabels aliases). Cost < $0.01. Unlocks a cheap caller candidate and the second judge family.
2. **A usable cheap caller.** The caller is ~₹20 of ₹35. Screen Sonnet, Neon/Hydrogen, Flash-Lite and gpt-oss as callers at 3–4 plans per setting, with the cached Opus caller as the reference.
3. **Batch API / files_settings and `/model/info`.** Ask the proxy admin for a key that may call `/model/info`, or for the batch/file settings; otherwise Batch is unknown. Recommendation: one question to the admin; no engineering.
4. **Context windows, rate limits.** Read them from provider docs and record in the registry; recommendation: add a `model_facts.yaml` (sourced, dated) before the screen.
5. **Local GPU.** None. Recommendation: do not pursue local serving; the API route is cheaper than a GPU for this volume.
6. **Alias hygiene.** Four proxy aliases and gemini-3.7-flash still serve Gemini 3.6 Flash. Recommendation: keep them blocked and pin the Gemini version used by name on the Vertex route.
7. **Unrotated Vertex key and open ports 5001/5005/9005.** Recommendation: rotate the key; identify those services.
