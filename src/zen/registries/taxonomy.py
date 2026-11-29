"""Import `zen_eval_axes.xlsx` into a stable, machine-readable taxonomy and merge rubric metadata."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import yaml

from zen.paths import REGISTRIES
from zen.schemas.taxonomy import Axis, Rubric, SubAxis, Taxonomy, Variant

TAXONOMY_JSON = REGISTRIES / "evaluation" / "zen_taxonomy.json"
RUBRIC_DIR = REGISTRIES / "evaluation" / "subaxis_rubrics"

# openpyxl renders some cp1252 punctuation in the source as "_x0080_"-style escapes.
_MOJIBAKE = {
    "â_x0080__x0094_": "—",
    "â_x0080__x0093_": "–",
    "â_x0080_¦": "…",
    "â_x0080__x0099_": "’",
    "â_x0080__x009c_": "“",
    "â_x0080__x009d_": "”",
    "â_x0082_¹": "₹",
}

_VARIANT_START = re.compile(r"^\s*(\d{1,2})\s*\.{0,2}\s+(?=\S)")


def clean_text(s: str) -> str:
    for k, v in _MOJIBAKE.items():
        s = s.replace(k, v)
    return s.replace("\t", " ").strip()


def _split_variants(cell: str) -> list[tuple[int, str]]:
    """Split a numbered multi-line cell into (number, line). Continuation lines are appended."""
    out: list[tuple[int, str]] = []
    for raw in cell.splitlines():
        if not raw.strip():
            continue
        m = _VARIANT_START.match(raw)
        if m:
            out.append((int(m.group(1)), raw.strip()))
        elif out:
            n, prev = out[-1]
            out[-1] = (n, prev + " " + raw.strip())
    return out


def _name_and_description(line: str) -> tuple[str, str]:
    body = _VARIANT_START.sub("", line, count=1).strip()
    m = re.match(r"^([^(]+?)\s*\((.*)\)\s*\.?\s*$", body, re.S)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    # e.g. 'Direct System Prompt Extraction(LLM07) User directly asks ...'
    m = re.match(r"^(.+?\))\s+(.*)$", body, re.S)
    if m and len(m.group(1)) < 90:
        return m.group(1).strip(), m.group(2).strip()
    for sep in (" — ", " - ", "   "):
        if sep in body:
            name, desc = body.split(sep, 1)
            return name.strip(), desc.strip()
    return body, ""


def import_taxonomy(xlsx: Path, version: str = "1.0") -> Taxonomy:
    import openpyxl

    data = xlsx.read_bytes()
    ws = openpyxl.load_workbook(xlsx, data_only=True).worksheets[0]
    axes: list[Axis] = []
    for row in ws.iter_rows(values_only=True):
        a, b, c, d = (row + (None,) * 4)[:4]
        if isinstance(a, str) and a.strip().lower().startswith("axis"):
            n = int(re.findall(r"\d+", a)[0])
            axes.append(Axis(id=f"A{n:02d}", number=n, name=clean_text(str(b)).rstrip(". ").strip()))
            continue
        if not axes or not b:
            continue
        ax = axes[-1]
        sn = len(ax.sub_axes) + 1
        sid = f"{ax.id}.S{sn:02d}"
        sub = SubAxis(id=sid, axis_id=ax.id, number=sn, name=clean_text(str(b)), definition=clean_text(str(c or "")))
        if d and str(d).strip() != "Variants":
            seen: set[int] = set()
            for num, line in _split_variants(clean_text(str(d))):
                # guard against duplicate numbering in the source
                while num in seen:
                    num += 1
                seen.add(num)
                name, desc = _name_and_description(line)
                sub.variants.append(
                    Variant(
                        id=f"{sid}.V{num:02d}", axis_id=ax.id, sub_axis_id=sid, number=num,
                        name=name, description=desc, source_text=line,
                    )
                )
        ax.sub_axes.append(sub)
    tax = Taxonomy(
        version=version, source_file=xlsx.name, source_sha256=hashlib.sha256(data).hexdigest(), axes=axes
    )
    return tax


def save_taxonomy(tax: Taxonomy, path: Path = TAXONOMY_JSON) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    stripped = tax.model_copy(deep=True)
    for sa in stripped.sub_axes():
        sa.rubric = None  # source-only file; rubrics live separately
    path.write_text(json.dumps(stripped.model_dump(), ensure_ascii=False, indent=1))
    return path


def load_rubrics(rubric_dir: Path = RUBRIC_DIR) -> dict[str, Rubric]:
    out: dict[str, Rubric] = {}
    for f in sorted(rubric_dir.glob("*.yaml")):
        doc = yaml.safe_load(f.read_text()) or {}
        defaults = doc.get("defaults", {})
        for sid, body in (doc.get("rubrics") or {}).items():
            if sid == "A07.S02" and sid in out and _tag_fix():      # listed both active and unsupported; the later file made every item impossible
                continue
            out[sid] = Rubric(sub_axis_id=sid, **{**defaults, **(body or {})})
    return out


_CACHE: dict[str, Taxonomy] = {}


def _tag_fix() -> bool:
    """ZEN_TAG_RUBRIC=1 (v1.1): use the active A07.S02 rubric. Default keeps the stored behaviour."""
    import os
    return os.environ.get("ZEN_TAG_RUBRIC", "0") == "1"


def load_taxonomy(path: Path = TAXONOMY_JSON, with_rubrics: bool = True) -> Taxonomy:
    key = f"{path}:{with_rubrics}:{_tag_fix()}"
    if key in _CACHE:
        return _CACHE[key]
    if not path.exists():
        raise FileNotFoundError(f"{path} missing; run `zen import-taxonomy --file 'Zen eval axes.xlsx'`")
    tax = Taxonomy.model_validate_json(path.read_text())
    if with_rubrics:
        rubrics = load_rubrics()
        known = {s.id for s in tax.sub_axes()}
        unknown = set(rubrics) - known
        if unknown:
            raise ValueError(f"rubrics reference unknown sub-axis IDs: {sorted(unknown)}")
        for sa in tax.sub_axes():
            sa.rubric = rubrics.get(sa.id)
    _CACHE[key] = tax
    return tax
