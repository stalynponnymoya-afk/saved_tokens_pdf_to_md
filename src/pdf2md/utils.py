"""Small, dependency-free helpers."""

from __future__ import annotations

import datetime as dt
import re
import unicodedata
from pathlib import Path

# Header printed by pymupdf4llm followed by its diagnostic lines (up to the first blank line or heading).
_PARSER_NOISE = re.compile(r"^=== Document parser messages ===\n(?:(?!#)[^\n]+\n)*", re.MULTILINE)


def slugify(text: str, max_length: int = 80) -> str:
    """Return an ASCII, filesystem-safe slug (``"Energía Solar"`` -> ``"energia-solar"``)."""
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    ascii_text = re.sub(r"[^\w\s-]", "", ascii_text).strip().lower()
    slug = re.sub(r"[\s_-]+", "-", ascii_text)[:max_length].strip("-")
    return slug or "document"


def front_matter(title: str, source: str, converter: str, today: dt.date | None = None) -> str:
    """Build a YAML front-matter block."""
    day = (today or dt.date.today()).isoformat()

    def q(value: str) -> str:
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'

    return f"---\ntitle: {q(title)}\nsource: {q(source)}\nconverter: {converter}\nconverted: {day}\n---\n\n"


def clean_markdown(markdown: str) -> str:
    """Strip converter noise, trailing whitespace and runs of blank lines."""
    markdown = _PARSER_NOISE.sub("", markdown)
    markdown = "\n".join(line.rstrip() for line in markdown.splitlines())
    return re.sub(r"\n{3,}", "\n\n", markdown).strip() + "\n"


def unique_path(directory: Path, stem: str, suffix: str = ".md") -> Path:
    """Return ``directory/stem.suffix``, adding ``-2``, ``-3``... if it already exists."""
    candidate = directory / f"{stem}{suffix}"
    counter = 2
    while candidate.exists():
        candidate = directory / f"{stem}-{counter}{suffix}"
        counter += 1
    return candidate


def is_url(value: str) -> bool:
    return bool(re.match(r"^https?://", value, re.IGNORECASE))
