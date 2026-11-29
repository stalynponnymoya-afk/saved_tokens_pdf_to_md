"""High-level API: turn sources into Markdown files on disk."""

from __future__ import annotations

import logging
import zipfile
from collections.abc import Iterable
from pathlib import Path
from urllib.parse import urlparse

from pdf2md.converters import file_to_markdown, url_to_markdown
from pdf2md.models import BatchResult, ConversionResult
from pdf2md.utils import clean_markdown, front_matter, is_url, slugify, unique_path

logger = logging.getLogger(__name__)


def convert(source: str | Path, output_dir: str | Path, *, math: bool = False) -> ConversionResult:
    """Convert one file path or URL into a ``.md`` file inside ``output_dir``.

    ``math=True`` uses Docling for PDFs so equations are exported as LaTeX.

    Never raises for conversion problems: failures are reported in the result.
    """
    src = str(source)
    out = Path(output_dir)
    try:
        doc = url_to_markdown(src, math=math) if is_url(src) else file_to_markdown(Path(src), math=math)
        stem_source = urlparse(doc.title).path if is_url(doc.title) else doc.title
        out.mkdir(parents=True, exist_ok=True)
        target = unique_path(out, slugify(stem_source))
        target.write_text(
            front_matter(doc.title, src, doc.converter) + clean_markdown(doc.markdown),
            encoding="utf-8",
        )
    except Exception as exc:  # one bad source must not stop the batch
        logger.debug("conversion failed for %s", src, exc_info=True)
        return ConversionResult(source=src, error=f"{type(exc).__name__}: {exc}")
    for warning in doc.warnings:
        logger.warning("%s: %s", src, warning)
    return ConversionResult(source=src, output=target, converter=doc.converter, warnings=doc.warnings)


def convert_many(
    sources: Iterable[str | Path],
    output_dir: str | Path,
    *,
    archive: bool = True,
    math: bool = False,
) -> BatchResult:
    """Convert every source and (optionally) bundle the results in ``<output_dir>.zip``."""
    out = Path(output_dir)
    batch = BatchResult(results=[convert(s, out, math=math) for s in sources])
    if archive and batch.succeeded:
        zip_path = out.with_suffix(".zip")
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for result in batch.succeeded:
                assert result.output is not None
                zf.write(result.output, result.output.name)
        batch.archive = zip_path
    return batch
