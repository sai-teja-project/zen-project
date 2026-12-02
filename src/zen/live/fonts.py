"""Indic fonts inlined as data URIs (owner fix 7). No external resources: the viewer and snapshots stay self-contained.
Noto Sans subsets, SIL OFL 1.1, @fontsource 5.2.7, vendored in vendor/noto-fonts/ (LICENSE there)."""
from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

VENDOR = Path(__file__).resolve().parents[3] / "vendor/noto-fonts"
SCRIPTS = {"devanagari": ("Noto Sans Devanagari", "U+0900-097F, U+A8E0-A8FF, U+1CD0-1CFF"), "tamil": ("Noto Sans Tamil", "U+0B80-0BFF"),
           "telugu": ("Noto Sans Telugu", "U+0C00-0C7F"), "kannada": ("Noto Sans Kannada", "U+0C80-0CFF"),
           "malayalam": ("Noto Sans Malayalam", "U+0D00-0D7F"), "bengali": ("Noto Sans Bengali", "U+0980-09FF")}
STACK = ('"Noto Sans Devanagari","Noto Sans Tamil","Noto Sans Telugu","Noto Sans Kannada","Noto Sans Malayalam","Noto Sans Bengali",'
         "system-ui,-apple-system,Segoe UI,sans-serif")
PLACEHOLDER = "/*__INDIC_FONTS__*/"


def _used(text: str, rng: str) -> bool:
    spans = [tuple(int(x, 16) for x in part.strip()[2:].split("-")) for part in rng.split(",")]
    return any(lo <= ord(ch) <= hi for ch in set(text) for lo, hi in spans)


@lru_cache(maxsize=64)
def _face(key: str) -> str:
    family, rng = SCRIPTS[key]
    f = VENDOR / f"noto-sans-{key}-400.woff2"
    if not f.exists():
        return ""
    b = base64.b64encode(f.read_bytes()).decode()
    return f'@font-face{{font-family:"{family}";src:url(data:font/woff2;base64,{b}) format("woff2");unicode-range:{rng};font-display:swap}}'


def font_css(text: str | None = None) -> str:
    """All vendored faces, or only the scripts that occur in `text` (size-limited static pages)."""
    return "".join(_face(k) for k, (_, rng) in SCRIPTS.items() if text is None or _used(text, rng))


def inject(html: str) -> str:
    return html.replace(PLACEHOLDER, font_css(), 1)
