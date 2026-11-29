---
name: repo-deletion-recovery
description: Dev repo ~/zen_dev/Zen_Eval_Data_Engine was deleted 2026-11-19 and rebuilt by transcript replay; backups and off-machine persistence status
metadata:
  node_type: memory
  type: project
  originSessionId: ceba82ff-93de-40f8-94ca-0b8c9d103d4d
  modified: 2026-11-19T10:11:46.073Z
---

On 2026-11-19 (~07:25–07:31 UTC) the whole dev repo incl. data/ was deleted during a test run; cause unknown. It was rebuilt by
a sandboxed replay of the session transcript (tool + logs in ~/zen_recovery/, record in RECOVERY.md in the repo). V7 traces,
receipts, gate evidence, smoke runs and the AUT-C22 grounding output are permanently lost.

**Why:** there was no git remote and no disk snapshot for VM disk maya-swara-india.
**How to apply:** after every commit write a verified git bundle to ~/zen_backups (same VM, interim only); the user must supply a
private Git remote + versioned artifact storage before any paid run. Run long jobs detached (setsid nohup). Check pytest's own
exit code, not tail's. Never present replay-generated data as original evidence.
