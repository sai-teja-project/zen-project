"""Domain package contract. The core loads every domain-specific element through `load(name)`; nothing in the
generic engine names a domain. A package = declarative data under registries/domains/<name>/ (catalog.yaml,
tools.yaml, scenarios/*.yaml, realization.yaml, levers.yaml, sampling.yaml or a pointer) + tested tool handlers in
zen.domains.<name> exposing PACKAGE."""
from __future__ import annotations

import importlib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable

import yaml


@dataclass(frozen=True)
class DomainPackage:
    name: str
    impls: dict[str, Callable]                                   # tool name -> handler(sandbox, args) -> result
    apply_business_conditions: Callable[[dict, dict], dict]      # sampled business conditions -> initial state
    sampling_path: Path                                          # sampler config for this domain
    skill_map: dict[str, list[str]] = field(default_factory=dict)  # archetype -> spoken-skill tags (optional)
    description: str = "Indian business voice agents"            # used in reviewer prompts
    version: str = "unversioned"                                  # domain registry version recorded on traces
    business_name: Callable[[Any], str] = lambda rd: "the business"          # region defaults -> business name
    english_terms: Callable[[Any], list[str]] = lambda lang: []              # domain words usually kept in English
    visible_records: Callable[[Any, dict], dict] | None = None    # (archetype, state) -> agent screen-pop
    context_lines: Callable[[dict], list[str]] | None = None      # call context -> prompt lines

    def records(self, sd, state: dict) -> dict:
        if self.visible_records:
            return self.visible_records(sd, state)
        cid = next(iter(state.get("customers", {})), None)          # generic default: customer id + name only
        return {"customer_id": cid, "customer_name": state["customers"][cid].get("name")} if cid else {}

    def context(self, ctx: dict) -> list[str]:
        if self.context_lines:
            return self.context_lines(ctx)
        return [f"- {k}: {v}." for k, v in ctx.items() if k not in ("now", "weekday")]

    def make_sandbox(self, state: dict[str, Any], fault_plan: list[dict[str, Any]] | None = None, tool_names: list[str] | None = None):
        from zen.environment.sandbox import Sandbox
        from zen.registries.domain import load_tools
        tools = load_tools(self.name)
        if tool_names is not None:
            tools = {k: v for k, v in tools.items() if k in tool_names}
        missing = set(tools) - set(self.impls)
        if missing:
            raise RuntimeError(f"{self.name}: tools without implementation: {sorted(missing)}")
        return Sandbox(state, tools, self.impls, fault_plan)

    def sampling_config(self) -> dict[str, Any]:
        return yaml.safe_load(self.sampling_path.read_text(encoding="utf-8"))

    def faults(self) -> dict[str, dict[str, dict[str, str]]]:
        """Diagnostic fault plans: sub-axis -> archetype -> {tool: fault type} (registries/domains/<d>/levers.yaml)."""
        from zen.registries.domain import domain_dir
        p = domain_dir(self.name) / "levers.yaml"
        return (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("faults", {}) if p.exists() else {}


@lru_cache(maxsize=16)
def load(name: str) -> DomainPackage:
    try:
        mod = importlib.import_module(f"zen.domains.{name}")
    except ModuleNotFoundError as e:
        raise ValueError(f"no domain package 'zen.domains.{name}'") from e
    pkg = getattr(mod, "PACKAGE", None)
    if not isinstance(pkg, DomainPackage):
        raise ValueError(f"zen.domains.{name} does not export a DomainPackage named PACKAGE")
    return pkg
