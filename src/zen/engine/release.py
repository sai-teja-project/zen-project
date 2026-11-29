"""Immutable, versioned release manifest: every artifact hashed; a released version can never be overwritten."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any


def build_manifest(release_dir: Path, version: str, meta: dict[str, Any]) -> dict[str, Any]:
    m = release_dir / "MANIFEST.json"
    if m.exists():
        raise FileExistsError(f"{release_dir} already released as {json.loads(m.read_text())['version']}; publish a new version + errata")
    files = {str(p.relative_to(release_dir)): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(release_dir.rglob("*")) if p.is_file()}
    man = {"version": version, "created": time.strftime("%Y-%m-%dT%H:%M:%S"), "files": files,
           "content_hash": hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest(), **meta}
    m.write_text(json.dumps(man, indent=1)); return man


def verify_manifest(release_dir: Path) -> list[str]:
    man = json.loads((release_dir / "MANIFEST.json").read_text()); probs = []
    for f, h in man["files"].items():
        p = release_dir / f
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != h:
            probs.append(f"changed or missing: {f}")
    extra = {str(p.relative_to(release_dir)) for p in release_dir.rglob("*") if p.is_file()} - set(man["files"]) - {"MANIFEST.json"}
    return probs + [f"not in manifest: {f}" for f in sorted(extra)]
