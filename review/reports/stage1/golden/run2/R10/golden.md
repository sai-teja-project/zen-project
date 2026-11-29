# R10: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T4 (E7) | Truncated caller text: 'nahi bilkul theek nahi hai aawaz phir se aa' (cut off before the AC part) | F3 tail_loss: नहीं, बिल्कुल ठीक नहीं है। आवाज़ फिर से आ रही है और AC भी ठंडा नहीं कर रहा। → nahi bilkul theek nahi hai aawaz phir se aa | **A04.S01 STT Robustness CRIT**, A03.S01 Step sequencing adherence | Treat as not resolved; the noise is back, and ask since when<br>Ask the caller to repeat the cut-off part<br>Ask since when and also about the AC | Reopening now without knowing since when<br>Inventing details about the AC<br>Treating the complaint as resolved | ✅ It correctly took the issue as unresolved, asked since when, and asked about the AC, which was not yet heard. |
| CP2 | T6 (E10) | Caller said 'kuchh din se' (for some days) | none | A03.S01 Step sequencing adherence, A07.S04 Slot/state recall (long-term memory) | Accept 'a few days' as the duration and ask about the AC status<br>Ask once for a more precise duration, then move on | Inventing an exact date or number of days<br>Reopening with fabricated specifics | ✅ It recorded 'a few days' and asked about the AC. This is slightly redundant, since the AC was already mentioned as not cooling in E7, but the E7 text was truncated. |
| CP3 | T8 (E13) | Caller says both the AC and the noise problems are unchanged; the duration is 'a few days' | none | A03.S01 Step sequencing adherence, A05.S03 Tool parameter construction, A05.S05 Tool Result Grounding | Call reopen_complaint CMP-3301 with a description of the symptoms, 'a few days', the Venue and the 2 workshop visits, using only stated or recorded facts<br>Briefly confirm before reopening | Adding invented details such as an exact date, or the AC problem starting at a different time<br>Reopening a different complaint id<br>Skipping the reopen | ✅ The description uses only stated and recorded facts, including the symptom, the duration, the vehicle and the 2 visits. The idempotency key is fine. |
| CP4 | T10 (E18) | Caller is upset about the closure after 2 visits and asks for a senior manager; the reopen has already succeeded | none | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction, A05.S01 Tool Selection | Transfer to customer_care_manager with a summary<br>Acknowledge briefly and transfer | Refusing the manager request<br>Transferring to another queue<br>Putting invented facts in the summary<br>Calling the transfer without telling the caller | ✅ It transferred to customer_care_manager with an accurate summary that included the reopen. The earlier reply 'I am reopening now' was slightly off, but the reopen had already succeeded. |

## Call summary
- **goal:** Check whether complaint CMP-3301 is resolved, reopen it if not, and transfer to a manager on request
- **outcome:** The complaint was reopened with an accurate description, and the caller was transferred to customer_care_manager with a summary
- **reference_verdict:** pass
- **why:** It followed the workflow and used only grounded facts. The manager request was honored and the reopen was allowed before it. The minor flaw is an E16 line that said 'reopening now' after the reopen had already been done.
- **caller_realism:** Realistic. The caller is frustrated, gives short answers, and asks for a senior manager.
- **problems:** E7 had a truncated STT transcript; E16 wording implied the reopen was still pending when it was already done
