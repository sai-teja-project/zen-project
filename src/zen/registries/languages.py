"""Language registry: one YAML per locale under registries/languages/. No language rules live in engine code."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field

from zen.paths import REGISTRIES

LANG_DIR = REGISTRIES / "languages"


class STTOperators(BaseModel):
    negation_tokens: list[str] = Field(default_factory=list)  # dropping these flips meaning
    affirmation_tokens: list[str] = Field(default_factory=list)
    number_confusions: list[list[str]] = Field(default_factory=list)  # pairs that STT confuses
    phonetic_pairs: list[list[str]] = Field(default_factory=list)
    segmentation_examples: list[list[str]] = Field(default_factory=list)
    code_switch_errors: list[list[str]] = Field(default_factory=list)
    calibrated_from_real_stt: bool = False  # True only once operators are fitted to production STT logs


class RegionDefaults(BaseModel):
    city: str
    dealer: str
    reg_prefix: str
    agent_names: list[str]
    customer_names: list[str]


class LanguageProfile(BaseModel):
    model_config = {"populate_by_name": True}

    id: str
    locale: str
    name: str
    native_name: str
    script: str
    script_unicode_ranges: list[list[int]]  # inclusive [start, end] code points
    shares_script_with: list[str] = Field(default_factory=list)
    regions: list[dict[str, Any]] = Field(default_factory=list)
    region_defaults: RegionDefaults
    speech_register: str = Field(alias="register")
    politeness_forms: list[str] = Field(default_factory=list)
    backchannels: list[str] = Field(default_factory=list)
    fillers: list[str] = Field(default_factory=list)
    self_correction_markers: list[str] = Field(default_factory=list)
    temporal_expressions: dict[str, str] = Field(default_factory=dict)
    weekday_names: list[str] = Field(default_factory=list)
    number_conventions: list[str] = Field(default_factory=list)
    automotive_terms_retained_in_english: list[str] = Field(default_factory=list)
    automotive_terms_native: dict[str, str] = Field(default_factory=dict)
    code_mixing: dict[str, Any] = Field(default_factory=dict)
    plausible_switch_partners: list[str] = Field(default_factory=list)
    language_switch_policy: str = "mirror_explicit_requests_only"
    script_policy: dict[str, Any] = Field(default_factory=dict)
    romanized_markers: list[str] = Field(default_factory=list)  # romanised vernacular tokens => script violation
    native_markers: list[str] = Field(default_factory=list)  # frequent native-script words that identify this language
    stt_operators: STTOperators = Field(default_factory=STTOperators)
    rubric_extensions: dict[str, list[str]] = Field(default_factory=dict)  # sub-axis id -> extra criteria
    native_review: dict[str, Any] = Field(default_factory=lambda: {"required": True, "sample_rate": 0.1})
    registry_version: str = "0.1"
    status_note: str = ""

    def in_script(self, ch: str) -> bool:
        cp = ord(ch)
        return any(a <= cp <= b for a, b in self.script_unicode_ranges)


_CACHE: dict[str, LanguageProfile] = {}


def load_language(lang: str) -> LanguageProfile:
    if lang not in _CACHE:
        p = LANG_DIR / f"{lang}.yaml"
        if not p.exists():
            raise KeyError(f"language {lang} not in registry ({LANG_DIR})")
        _CACHE[lang] = LanguageProfile.model_validate(yaml.safe_load(p.read_text()))
    return _CACHE[lang]


def available_languages(path: Path = LANG_DIR) -> list[str]:
    return sorted(p.stem for p in path.glob("*.yaml"))


def registry_version() -> str:
    return "+".join(f"{l}@{load_language(l).registry_version}" for l in available_languages())
