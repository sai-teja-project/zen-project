"""Final outbound payload privacy check for every generation method (2026-11-19).

Wraps a provider Client. Before any request leaves the machine, the whole payload (system prompt, messages, tool
schemas) is scanned for identifier-like strings. Values that occur in the synthetic world state or the approved
situation file are allowed (they are synthetic by construction); anything else blocks the request with
OutboundPrivacyError and is logged. Pattern matching is a safety net, not proof of de-identification."""
from __future__ import annotations

import json
from typing import Any

from zen.linguistics.guidance import PII


class OutboundPrivacyError(RuntimeError):
    pass


class PrivacyGuardClient:
    def __init__(self, client, allowed_values: set[str], log: list[dict[str, Any]] | None = None,
                 payloads: list[dict[str, Any]] | None = None):
        self.client, self.allowed, self.log = client, set(allowed_values), log if log is not None else []
        self.payloads = payloads            # exact outbound payloads, kept as experiment evidence
        self.p = client.p

    async def complete(self, req):
        blob = req.system + "".join((m.content or "") + json.dumps(m.tool_calls or [], ensure_ascii=False) for m in req.messages) + \
               json.dumps(req.tools or [], ensure_ascii=False)
        found = [x for x in PII.findall(blob) if x not in self.allowed]
        where = []
        for x in found:                          # pattern kind + location only; the value itself is never logged
            loc = "system" if x in req.system else "tools" if x in json.dumps(req.tools or [], ensure_ascii=False) else \
                  next((f"message[{i}]:{m.role}" for i, m in enumerate(req.messages) if x in (m.content or "") + json.dumps(m.tool_calls or [], ensure_ascii=False)), "?")
            kind = "email" if "@" in x else "pan" if x[:5].isalpha() else f"digits:{sum(ch.isdigit() for ch in x)}"
            where.append({"kind": kind, "location": loc})
        self.log.append({"stage": req.stage, "ref": req.metadata.get("ref"), "checked_chars": len(blob), "blocked": bool(found),
                         "blocked_count": len(found), "blocked_where": where})
        if self.payloads is not None:
            self.payloads.append({"stage": req.stage, "ref": req.metadata.get("ref"), "system": req.system,
                                  "messages": [m.model_dump(exclude_none=True) for m in req.messages], "tools": [t.get("name") for t in req.tools or []],
                                  "blocked": bool(found)})
        # 2026-11-20 (user decision): all data is synthetic, so the guard runs in AUDIT mode by default (logged, not
        # blocked). ZEN_PRIVACY_BLOCK=1 restores fail-closed blocking (e.g. if real data ever enters the pipeline).
        if found and __import__("os").environ.get("ZEN_PRIVACY_BLOCK", "0") == "1":
            raise OutboundPrivacyError(f"{len(found)} identifier-like strings not from the synthetic world (request blocked)")
        return await self.client.complete(req)


def allowed_from(*objs: Any) -> set[str]:
    return {x for o in objs for x in PII.findall(json.dumps(o, ensure_ascii=False, default=str))}
