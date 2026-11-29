---
name: org-data-authorization
description: User states the team is authorised to use org production/customer call data; privacy guard is audit-only
metadata:
  node_type: memory
  type: user
  originSessionId: ceba82ff-93de-40f8-94ca-0b8c9d103d4d
  modified: 2026-11-20T11:11:58.938Z
---

On 2026-11-20 the user said the production/customer data (zen-agent-harness, call dispositions) is org data the team is
authorised to use, and that the simulation privacy guard should not block (all generated data is synthetic).

**Why:** the fail-closed outbound guard blocked a Q1 attempt on a model-invented 13-digit number.
**How to apply:** guard runs in audit mode (ZEN_PRIVACY_BLOCK=1 to re-enable). Production evidence may be used for
interaction intelligence; still keep raw extracts in ~/zen_private_prod and only aggregates in the repo, and production
read access still needs a working read-only MONGODB_URI (legacy credential was audit-rejected for write privileges).
Related: [[repo-deletion-recovery]]
