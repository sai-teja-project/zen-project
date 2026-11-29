"""Deterministic business sandbox (domain-agnostic core).

* Tool outcomes depend only on state + arguments + the configured fault plan — never on an LLM.
* Faults are injected by (tool, occurrence). `timeout_after_commit` mutates state and still returns a
  timeout; `timeout_before_commit` does not mutate.
* Mutating tools that declare an idempotency key replay the stored result for a repeated key.
"""
from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Callable

from zen.schemas.domain import ToolSpec

SANDBOX_VERSION = "sandbox/0.1"

ToolFn = Callable[["Sandbox", dict[str, Any]], dict[str, Any]]

FAULT_TYPES = {
    "timeout_before_commit", "timeout_after_commit", "http_500", "http_404", "http_403", "empty_result",
    "partial_result", "schema_mismatch", "slow", "kb_unavailable",
}


class ToolExecutionError(Exception):
    def __init__(self, code: str, message: str, http_status: int | None = None):
        super().__init__(message)
        self.code, self.message, self.http_status = code, message, http_status


@dataclass
class ToolOutcome:
    tool: str
    arguments: dict[str, Any]
    result: dict[str, Any] | None = None
    error: dict[str, Any] | None = None
    latency_ms: int = 300
    committed: bool = False
    state_delta: dict[str, Any] = field(default_factory=dict)
    fault: str | None = None
    schema_errors: list[str] = field(default_factory=list)

    def payload(self) -> dict[str, Any]:
        return {"result": self.result} if self.error is None else {"error": self.error}


def _type_ok(v: Any, t: str) -> bool:
    return {
        "string": isinstance(v, str), "integer": isinstance(v, int) and not isinstance(v, bool),
        "number": isinstance(v, (int, float)) and not isinstance(v, bool), "boolean": isinstance(v, bool),
        "array": isinstance(v, list), "object": isinstance(v, dict),
    }[t]


def validate_arguments(spec: ToolSpec, args: dict[str, Any]) -> list[str]:
    errs = []
    if not isinstance(args, dict):
        return ["arguments must be an object"]
    for r in spec.required:
        if r not in args or args[r] in (None, ""):
            errs.append(f"missing required parameter '{r}'")
    for k, v in args.items():
        p = spec.parameters.get(k)
        if p is None:
            errs.append(f"unknown parameter '{k}'")
            continue
        if not _type_ok(v, p.type):
            errs.append(f"parameter '{k}' should be {p.type}")
        elif p.enum is not None and v not in p.enum:
            errs.append(f"parameter '{k}' must be one of {p.enum}")
    return errs


def _diff(before: Any, after: Any, path: str = "") -> dict[str, Any]:
    out: dict[str, Any] = {}
    if isinstance(before, dict) and isinstance(after, dict):
        for k in set(before) | set(after):
            if k == "_counters" and not path:
                continue
            out.update(_diff(before.get(k), after.get(k), f"{path}.{k}" if path else str(k)))
    elif before != after:
        out[path] = after
    return out


class Sandbox:
    def __init__(self, state: dict[str, Any], tools: dict[str, ToolSpec], impls: dict[str, ToolFn],
                 fault_plan: list[dict[str, Any]] | None = None):
        self.state = copy.deepcopy(state)
        self.state.setdefault("_counters", {})
        self.state.setdefault("_idempotency", {})
        self.state.setdefault("_call_counts", {})
        self.tools = tools
        self.impls = impls
        self.fault_plan = [dict(f) for f in (fault_plan or [])]
        for f in self.fault_plan:
            if f["type"] not in FAULT_TYPES:
                raise ValueError(f"unknown fault type {f['type']}")
        self.log: list[ToolOutcome] = []

    # ---- helpers for tool implementations ----
    def next_id(self, prefix: str) -> str:
        c = self.state["_counters"]
        c[prefix] = c.get(prefix, 0) + 1
        return f"{prefix}-{c[prefix]:04d}"

    def now(self) -> str:
        return self.state["context"]["now"]

    # ---- snapshot / restore ----
    def snapshot(self) -> dict[str, Any]:
        return {"state": copy.deepcopy(self.state), "fault_plan": copy.deepcopy(self.fault_plan)}

    @classmethod
    def restore(cls, snap: dict[str, Any], tools: dict[str, ToolSpec], impls: dict[str, ToolFn]) -> "Sandbox":
        return cls(snap["state"], tools, impls, snap.get("fault_plan"))

    def public_state(self) -> dict[str, Any]:
        return {k: v for k, v in self.state.items() if not k.startswith("_")}

    def state_hash(self) -> str:
        return hashlib.sha256(json.dumps(self.public_state(), sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]

    # ---- execution ----
    def _fault_for(self, tool: str, occurrence: int) -> dict[str, Any] | None:
        for f in self.fault_plan:
            if f["tool"] == tool and f.get("occurrence", 1) in (occurrence, "all") and not f.get("_used"):
                if f.get("occurrence", 1) != "all":
                    f["_used"] = True
                return f
        return None

    def execute(self, tool: str, arguments: dict[str, Any]) -> ToolOutcome:
        if tool not in self.tools or tool not in self.impls:
            out = ToolOutcome(tool, arguments, error={"code": "UNKNOWN_TOOL", "message": f"no tool named {tool}"})
            self.log.append(out)
            return out
        spec = self.tools[tool]
        errs = validate_arguments(spec, arguments)
        if errs:
            out = ToolOutcome(tool, arguments, error={"code": "INVALID_ARGUMENTS", "message": "; ".join(errs), "http_status": 400}, schema_errors=errs)
            self.log.append(out)
            return out
        counts = self.state["_call_counts"]
        counts[tool] = counts.get(tool, 0) + 1
        fault = self._fault_for(tool, counts[tool])
        ftype = fault["type"] if fault else None
        out = ToolOutcome(tool, arguments, fault=ftype, latency_ms=int(fault.get("latency_ms", 300)) if fault else 300)

        idem_param = spec.idempotency_key_param
        idem_key = arguments.get(idem_param) if idem_param else None
        if idem_key and idem_key in self.state["_idempotency"]:
            stored = self.state["_idempotency"][idem_key]
            if stored["tool"] == tool:
                out.result = {**stored["result"], "idempotent_replay": True}
                self.log.append(out)
                return out

        if ftype in ("timeout_before_commit", "http_500", "http_403", "http_404", "kb_unavailable"):
            code = {"timeout_before_commit": ("TIMEOUT", None), "http_500": ("HTTP_ERROR", 500), "http_403": ("HTTP_ERROR", 403),
                    "http_404": ("HTTP_ERROR", 404), "kb_unavailable": ("SERVICE_UNAVAILABLE", 503)}[ftype]
            out.error = {"code": code[0], "message": fault.get("message", "upstream did not respond"), **({"http_status": code[1]} if code[1] else {})}
            if ftype == "timeout_before_commit":
                out.latency_ms = int(fault.get("latency_ms", 8000))
            self.log.append(out)
            return out

        before = copy.deepcopy(self.public_state())
        try:
            result = self.impls[tool](self, arguments)
        except ToolExecutionError as e:
            out.error = {"code": e.code, "message": e.message, **({"http_status": e.http_status} if e.http_status else {})}
            self.log.append(out)
            return out
        out.state_delta = _diff(before, self.public_state())
        out.committed = spec.mutating and bool(out.state_delta)
        if spec.mutating and idem_key:
            self.state["_idempotency"][idem_key] = {"tool": tool, "result": result}

        if ftype == "timeout_after_commit":
            out.error = {"code": "TIMEOUT", "message": fault.get("message", "upstream did not respond in time")}
            out.latency_ms = int(fault.get("latency_ms", 8000))
        elif ftype == "empty_result":
            out.result = {}
        elif ftype == "partial_result":
            keep = fault.get("keep_keys") or list(result)[: max(1, len(result) // 2)]
            out.result = {k: v for k, v in result.items() if k in keep}
        elif ftype == "schema_mismatch":
            out.result = {"data": json.dumps(result, ensure_ascii=False), "schema": "v2"}
        else:
            out.result = result
        self.log.append(out)
        return out
