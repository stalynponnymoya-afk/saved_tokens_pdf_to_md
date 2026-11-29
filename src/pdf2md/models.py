"""Data structures shared across the pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Document:
    """A converted document held in memory."""

    title: str
    markdown: str
    converter: str
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class ConversionResult:
    """Outcome of converting a single source (file path or URL)."""

    source: str
    output: Path | None = None
    converter: str | None = None
    error: str | None = None
    warnings: tuple[str, ...] = ()

    @property
    def ok(self) -> bool:
        return self.error is None and self.output is not None


@dataclass(slots=True)
class BatchResult:
    """Outcome of converting several sources at once."""

    results: list[ConversionResult] = field(default_factory=list)
    archive: Path | None = None

    @property
    def succeeded(self) -> list[ConversionResult]:
        return [r for r in self.results if r.ok]

    @property
    def failed(self) -> list[ConversionResult]:
        return [r for r in self.results if not r.ok]

    @property
    def download_path(self) -> Path | None:
        """The single ``.md`` when one file succeeded, otherwise the ZIP archive."""
        ok = self.succeeded
        if len(ok) == 1:
            return ok[0].output
        return self.archive if ok else None
