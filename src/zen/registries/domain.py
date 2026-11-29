"""Domain registry: import the source catalogue and load executable scenario definitions."""
from __future__ import annotations

import hashlib
import html as htmllib
import json
import re
from pathlib import Path

import yaml

from zen.paths import REGISTRIES
from zen.schemas.domain import (
    CallEvent,
    CallShape,
    CatalogScenario,
    CatalogUseCase,
    Composite,
    DomainCatalog,
    ScenarioDefinition,
    ToolSpec,
    Transition,
)


def domain_dir(domain: str) -> Path:
    return REGISTRIES / "domains" / domain


def _txt(s: str) -> str:
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def _rows(table_html: str) -> list[list[str]]:
    rows = []
    for tr in re.findall(r"<tr>(.*?)</tr>", table_html, re.S):
        rows.append(re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S))
    return rows


def _slug(s: str) -> str:
    return re.sub(r"[^A-Z0-9]+", "_", s.upper()).strip("_")[:40]


def import_catalog_html(path: Path, domain: str = "automotive", version: str = "1.0") -> DomainCatalog:
    """Parse the ZenVoice-Bench automotive catalogue page (automotive.html)."""
    raw = path.read_text(encoding="utf-8")
    sections = re.findall(r"<section>(.*?)</section>", raw, re.S)
    use_cases: list[CatalogUseCase] = []
    composites: list[Composite] = []
    transitions: list[Transition] = []
    events: list[CallEvent] = []
    shapes: list[CallShape] = []
    notes: list[str] = []
    name_to_id: dict[str, str] = {}
    for sec in sections:
        h2 = _txt((re.search(r"<h2>(.*?)</h2>", sec, re.S) or [None, ""])[1])
        table = (re.search(r"<table>(.*?)</table>", sec, re.S) or [None, ""])[1]
        m = re.match(r"(AUT-\d\d)\s+(.*)", h2)
        if m:
            meta = _txt((re.search(r"<p class=meta>(.*?)</p>", sec, re.S) or [None, ""])[1])
            uc = CatalogUseCase(id=m.group(1), name=m.group(2), meta=meta)
            for r in _rows(table)[1:]:
                sid, stage, name, direction = (_txt(c) for c in r[:4])
                uc.scenarios.append(CatalogScenario(id=sid, stage=stage, name=name, direction=direction.lower()))
                name_to_id[name] = sid
            use_cases.append(uc)
        elif h2.startswith("Composite calls"):
            for r in _rows(table)[1:]:
                cid, flow, scs, ucs, direction, also = (_txt(c) for c in r[:6])
                composites.append(Composite(
                    id=cid, flow=flow.replace("->", "→"), scenarios=[s.strip() for s in scs.split("+")],
                    use_cases=[u.strip() for u in ucs.split(",")], direction=direction.lower(),
                    also_on_call=[a.strip() for a in also.split(";") if a.strip()],
                ))
        elif h2.startswith("How calls move"):
            for r in _rows(table):
                if len(r) < 2:
                    continue
                src = re.search(r"<span class=m>(AUT-\d\d-S\d+)</span>", r[0])
                if not src:
                    continue
                for li in re.findall(r"<li>(.*?)</li>", r[1], re.S):
                    tgt_name = _txt((re.search(r"<b>(.*?)</b>", li, re.S) or [None, ""])[1])
                    reason = _txt((re.search(r"<span class=meta>(.*?)</span>", li, re.S) or [None, ""])[1])
                    transitions.append(Transition(
                        from_scenario=src.group(1), to_scenario=tgt_name, reason=reason,
                        used_in_composite="in a composite" in li,
                    ))
        elif h2.startswith("Things that can happen"):
            for r in _rows(table)[1:]:
                name, desc = _txt(r[0]), _txt(r[1])
                events.append(CallEvent(id="EVT_" + _slug(name), name=name, description=desc))
        elif h2.startswith("Call shapes"):
            for r in _rows(table)[1:]:
                name, ex = _txt(r[0]), _txt(r[1])
                shapes.append(CallShape(id="SHAPE_" + _slug(name), name=name, example=ex))
        elif h2:
            notes.append(_txt(sec)[:4000])
    for t in transitions:  # resolve target scenario names to IDs
        t.to_scenario = name_to_id.get(t.to_scenario, t.to_scenario)
    unresolved = [t.to_scenario for t in transitions if not re.match(r"AUT-\d\d-S\d+$", t.to_scenario)]
    if unresolved:
        raise ValueError(f"unresolved transition targets: {unresolved[:5]}")
    return DomainCatalog(
        domain=domain, version=version, source=path.name,
        source_sha256=hashlib.sha256(raw.encode()).hexdigest(),
        use_cases=use_cases, composites=composites, transitions=transitions,
        call_events=events, call_shapes=shapes, notes=notes,
    )


def import_catalog(path: Path, domain: str) -> DomainCatalog:
    if path.suffix in (".html", ".htm"):
        return import_catalog_html(path, domain)
    data = json.loads(path.read_text()) if path.suffix == ".json" else yaml.safe_load(path.read_text())
    return DomainCatalog.model_validate(data)


def save_catalog(cat: DomainCatalog) -> Path:
    p = domain_dir(cat.domain) / "catalog.yaml"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(yaml.safe_dump(cat.model_dump(), allow_unicode=True, sort_keys=False, width=140))
    return p


def load_catalog(domain: str) -> DomainCatalog:
    return DomainCatalog.model_validate(yaml.safe_load((domain_dir(domain) / "catalog.yaml").read_text()))


def load_tools(domain: str) -> dict[str, ToolSpec]:
    import os
    doc = yaml.safe_load((domain_dir(domain) / "tools.yaml").read_text())
    tools = doc["tools"]
    if os.environ.get("ZEN_TOOL_CHAIN") == "1" and (domain_dir(domain) / "tool_chain_v1.yaml").exists():
        # tool-chain/1 (2026-11-25, A05.S06): the second call of a dependent pair takes an id only the first call returns
        ov = yaml.safe_load((domain_dir(domain) / "tool_chain_v1.yaml").read_text())["tools"]
        tools = [{**t, **ov[t["name"]]} if t["name"] in ov else t for t in tools]
    return {t["name"]: ToolSpec.model_validate(t) for t in tools}


def _rename(o, m: dict):
    if isinstance(o, dict):
        return {m.get(k, k): _rename(v, m) for k, v in o.items()}
    return [_rename(v, m) for v in o] if isinstance(o, list) else (m.get(o, o) if isinstance(o, str) else o)


def contract_overlay(domain: str) -> dict:
    """domain-contracts/2, only with ZEN_DOMAIN_CONTRACTS=2 (default 1 = files as they are)."""
    import os
    v = os.environ.get("ZEN_DOMAIN_CONTRACTS", "1")
    if v not in ("1", "2", "3"):
        raise ValueError(f"unknown ZEN_DOMAIN_CONTRACTS {v!r}")
    f = domain_dir(domain) / "contracts_v2.yaml"
    o = yaml.safe_load(f.read_text()) if v in ("2", "3") and f.exists() else {}
    if v == "3":                       # domain-contracts/3 = 2 + policy text additions
        o["policy_append"] = yaml.safe_load((domain_dir(domain) / "contracts_v3.yaml").read_text())["policy_append"]
    return o


def apply_overlay(doc: dict, o: dict) -> dict:
    norm = lambda s: " ".join(s.split())
    doc = {**doc}
    if o.get("rename_field"):
        doc = _rename(doc, o["rename_field"])
    if o.get("workflow"):
        doc["workflow"] = o["workflow"]
    for key, field in (("workflow_replace", "workflow"), ("reasons_replace", "customer_reasons")):
        for old, new in (o.get(key) or {}).items():
            hit = [i for i, x in enumerate(doc[field]) if norm(x) == norm(old)]
            if len(hit) != 1:
                raise ValueError(f"contract overlay: {old[:50]!r} matched {len(hit)} entries of {field}")
            doc[field] = [new if i == hit[0] else x for i, x in enumerate(doc[field])]
    if set(p["id"] for p in o.get("add_policies") or []) & set(p["id"] for p in doc.get("policies") or []):
        raise ValueError("contract overlay: policy id already exists")
    doc["policies"] = list(doc.get("policies") or []) + list(o.get("add_policies") or [])
    doc["tools"] = list(doc["tools"]) + [t for t in o.get("add_tools") or [] if t not in doc["tools"]]
    return doc


def load_scenarios(domain: str, include_grounded: bool = True) -> dict[str, ScenarioDefinition]:
    """Hand-written archetypes + compositions compiled by the grounding stage (registries/domains/<d>/grounded/*/)."""
    out = {}
    files = sorted((domain_dir(domain) / "scenarios").glob("*.yaml"))
    if include_grounded:
        files += sorted((domain_dir(domain) / "grounded").glob("*/scenarios/*.yaml"))
    full = contract_overlay(domain); ov = (full.get("scenarios") or {}); pa = full.get("policy_append") or {}
    for f in files:
        doc = yaml.safe_load(f.read_text())
        if pa:
            doc["policies"] = [{**p, "text": p["text"].rstrip() + " " + pa[p["id"]]} if p.get("id") in pa else p for p in doc.get("policies") or []]
        sd = ScenarioDefinition.model_validate(apply_overlay(doc, ov[doc["id"]]) if doc.get("id") in ov else doc)
        out[sd.id] = sd
    return out


def check_scenarios_against_catalog(domain: str) -> list[str]:
    """Referential integrity between executable scenarios, the catalogue and the tool registry."""
    cat, tools, scs = load_catalog(domain), load_tools(domain), load_scenarios(domain)
    problems = []
    ids = cat.scenario_ids()
    moves = cat.allowed_moves()
    for sd in scs.values():
        for s in sd.catalog_scenarios:
            if s not in ids:
                problems.append(f"{sd.id}: unknown catalogue scenario {s}")
        if sd.composite:
            try:
                comp = cat.composite(sd.composite)
                if comp.scenarios != sd.catalog_scenarios:
                    problems.append(f"{sd.id}: scenarios differ from composite {sd.composite}")
            except KeyError:
                problems.append(f"{sd.id}: unknown composite {sd.composite}")
        for a, b in zip(sd.catalog_scenarios, sd.catalog_scenarios[1:]):
            if (a, b) not in moves and not sd.composite:
                problems.append(f"{sd.id}: transition {a}->{b} not in catalogue")
        for t in sd.tools:
            if t not in tools:
                problems.append(f"{sd.id}: unknown tool {t}")
    return problems
