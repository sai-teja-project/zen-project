# Amendment 2026-11-29: GOLD-T1 model roles (owner)

The owner amended the GOLD-T1 milestone:
- **Reference agent:** gemini-4-neon at HIGH thinking, via direct Vertex, with live tools. The style tightener also runs on Neon.
- **Caller:** Claude Opus 5.5.
- **Blocking audit and blind check:** Opus 5.5 plus DeepSeek. No Gemini model judges.
- **Discrimination probe:** Opus (strong) against DeepSeek (weak), judged by Hydrogen. The judge (Hydrogen) and the agent author (Neon) share the Gemini family; this is reported as a limitation.

**Code changes:**
- `src/zen/providers/hygiene.py`: `ENGINE_OPUS_PROFILES = {"engine-claude-opus"}` is the single profile through which Opus may take these engine roles. Every other Opus use is still candidate-only.
- Opus never writes agent turns.
- `src/zen/providers/canary.py` refuses a run where any auditor shares the agent's family.
