"""Project path resolution. ZEN_HOME overrides; otherwise the nearest ancestor of cwd holding `registries/`."""
from __future__ import annotations

import os
from pathlib import Path


def project_root() -> Path:
    env = os.environ.get("ZEN_HOME")
    if env:
        return Path(env).resolve()
    here = Path.cwd().resolve()
    for p in [here, *here.parents]:
        if (p / "registries").is_dir() and (p / "configs").is_dir():
            return p
    # fall back to the repository this package was installed from
    return Path(__file__).resolve().parents[2]


ROOT = project_root()
REGISTRIES = ROOT / "registries"
CONFIGS = ROOT / "configs"
PROMPTS = ROOT / "prompts"
DATA = ROOT / "data"


def dataset_dir(name: str) -> Path:
    d = DATA / "datasets" / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def benchmark_dir(version: str) -> Path:
    return DATA / "benchmark_versions" / version
