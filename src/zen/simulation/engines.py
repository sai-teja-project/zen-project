"""Generation-engine identity (engines/1, owner decision 2026-11-23: one benchmark platform, two engines).

- Engine W (author-mode): PRIMARY for controlled, targeted single-response benchmark construction. One author writes both
  sides with the target known; the candidate never sees it.
- Engine C (independent simulation): SUPPORTED for independent agent-customer interaction and emergent-conversation
  research.

Both share the domain metadata, the authoritative sandbox and signed receipts, the linguistic and production-derived
knowledge, the speech/recognition runtime, the taxonomy and contracts, discovery, verification, mutation qualification
and manifests. Only the generator differs, so identity is recorded on every trace (provenance.effective_generation),
every exported item (hidden.qualification.generator) and every manifest item (generator)."""
from __future__ import annotations

ENGINES_VERSION = "engines/1"


def identity(method: str) -> dict:
    from zen.simulation.engine import SIM_VERSION
    if method == "W":
        from zen.simulation.author_mode import AUTHOR_MODE_VERSION
        return {"engine": "W", "engine_name": "author-mode", "engine_version": AUTHOR_MODE_VERSION, "role": "primary",
                "runtime_version": SIM_VERSION, "registry": ENGINES_VERSION}
    return {"engine": method, "engine_name": "independent-simulation" if method == "C" else f"method-{method}",
            "engine_version": SIM_VERSION, "role": "supported" if method == "C" else "legacy",
            "runtime_version": SIM_VERSION, "registry": ENGINES_VERSION}


def of_trace(trace: dict) -> dict:
    """Identity of a stored trace. Traces written before engines/1 are inferred from provenance.generator / notes and
    marked inferred (historical traces are never edited)."""
    p = (trace or {}).get("provenance") or {}
    eg = (p.get("effective_generation") or {}).get("generator_engine")
    if eg:
        return eg
    gen = p.get("generator") or ""
    method = gen.split(":")[1] if gen.count(":") >= 2 else "?"
    idn = identity(method) if method in ("W", "C") else {"engine": method}
    if method == "W" and not any("author-mode/" in n for n in p.get("notes") or []):
        idn["engine_version"] = "unknown"
    return {**idn, "inferred": True}
