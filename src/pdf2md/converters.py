"""Format-specific converters.

Engine choice (benchmarked during the feasibility study):

* PDF              -> ``pymupdf4llm``  keeps headings, bold, lists and ruled tables
* HTML / web pages -> ``trafilatura``  extracts the main article, drops nav/footer/ads
* DOCX/PPTX/XLSX   -> ``markitdown``   fallback for Office and other formats
* PDF + ``math``   -> ``docling``      layout models + CodeFormula: equations become LaTeX
"""

from __future__ import annotations

import contextlib
import functools
import io
import logging
import re
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from pdf2md.models import Document

USER_AGENT = "Mozilla/5.0 (compatible; pdf2md/1.0; +https://github.com)"
MAX_DOWNLOAD_BYTES = 100 * 1024 * 1024  # 100 MB
MIN_CHARS_PER_PAGE = 20  # below this a PDF is most likely scanned (image-only)

PDF_SUFFIXES = frozenset({".pdf"})
HTML_SUFFIXES = frozenset({".html", ".htm"})
OFFICE_SUFFIXES = frozenset({".docx", ".pptx", ".xlsx", ".xls", ".epub", ".csv", ".json", ".xml"})
SUPPORTED_SUFFIXES = PDF_SUFFIXES | HTML_SUFFIXES | OFFICE_SUFFIXES
MATH_INSTALL_HINT = 'math mode needs Docling: pip install "pdf2md-pipeline[math]"'

# Docling sometimes ends display equations with a LaTeX line break: ``... \\$$``.
_TRAILING_LATEX_BREAK = re.compile(r"\s*\\\\\s*\$\$")


class ConversionError(RuntimeError):
    """Raised when a source cannot be converted."""


@functools.cache
def _route_pymupdf_messages_to_logging() -> None:
    """Send PyMuPDF/pymupdf4llm diagnostics to the ``pymupdf`` logger (DEBUG) instead of stdout."""
    import pymupdf

    pymupdf.set_messages(  # type: ignore[no-untyped-call]
        pylogging=True, pylogging_name="pymupdf", pylogging_level=logging.DEBUG
    )


def _pdf_info(path: Path) -> tuple[str, int]:
    """Return ``(title, page_count)`` from the PDF metadata."""
    import pymupdf

    with pymupdf.open(path) as doc:  # type: ignore[no-untyped-call]
        title = ((doc.metadata or {}).get("title") or "").strip() or path.stem
        return title, doc.page_count


def _scanned_warnings(markdown: str, pages: int) -> tuple[str, ...]:
    text_chars = len("".join(markdown.split()))
    if text_chars < MIN_CHARS_PER_PAGE * max(pages, 1):
        return (
            f"Very little extractable text ({text_chars} chars / {pages} pages): "
            "the PDF is probably scanned and needs OCR.",
        )
    return ()


def pdf_to_markdown(path: Path) -> Document:
    """Fast PDF conversion (CPU-only, no models)."""
    import pymupdf4llm

    title, pages = _pdf_info(path)
    _route_pymupdf_messages_to_logging()
    with contextlib.redirect_stdout(io.StringIO()):  # it also emits stray print() calls
        markdown = pymupdf4llm.to_markdown(str(path))
    return Document(
        title=title, markdown=markdown, converter="pymupdf4llm", warnings=_scanned_warnings(markdown, pages)
    )


@functools.cache
def _docling_converter() -> Any:
    """Build (once per process) a Docling converter with formula enrichment enabled."""
    try:
        from docling.datamodel.base_models import InputFormat
        from docling.datamodel.pipeline_options import PdfPipelineOptions
        from docling.document_converter import DocumentConverter, PdfFormatOption
    except ImportError as exc:
        raise ConversionError(MATH_INSTALL_HINT) from exc

    options = PdfPipelineOptions(do_formula_enrichment=True, do_ocr=False)
    return DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)})


def tidy_latex(markdown: str) -> str:
    """Remove trailing ``\\\\`` line breaks that Docling leaves at the end of display equations."""
    return _TRAILING_LATEX_BREAK.sub("$$", markdown)


def pdf_to_markdown_math(path: Path) -> Document:
    """Formula-aware PDF conversion: display equations are exported as ``$$...$$`` LaTeX.

    Slower than :func:`pdf_to_markdown` (about 10 s/page on CPU, much faster on GPU) and
    downloads about 1 GB of models from Hugging Face on first use.
    """
    title, pages = _pdf_info(path)
    result = _docling_converter().convert(str(path))
    markdown = tidy_latex(result.document.export_to_markdown())
    return Document(
        title=title, markdown=markdown, converter="docling", warnings=_scanned_warnings(markdown, pages)
    )


def _pdf(path: Path, math: bool) -> Document:
    return pdf_to_markdown_math(path) if math else pdf_to_markdown(path)


def html_to_markdown(html: str | bytes, source: str) -> Document:
    import trafilatura

    markdown = trafilatura.extract(
        html,
        output_format="markdown",
        include_tables=True,
        include_formatting=True,
        include_links=True,
        include_images=False,
        favor_recall=True,
        url=source,
    )
    if not markdown:
        raise ConversionError("no main content found in the HTML page")
    meta = trafilatura.extract_metadata(html, default_url=source)
    title = (meta.title if meta and meta.title else "") or source
    return Document(title=title, markdown=markdown, converter="trafilatura")


def office_to_markdown(path: Path) -> Document:
    from markitdown import MarkItDown

    result = MarkItDown().convert(str(path))
    return Document(title=result.title or path.stem, markdown=result.text_content, converter="markitdown")


def file_to_markdown(path: Path, *, math: bool = False) -> Document:
    """Convert a local file. ``math`` only affects PDFs."""
    if not path.is_file():
        raise FileNotFoundError(f"file not found: {path}")
    suffix = path.suffix.lower()
    if suffix in PDF_SUFFIXES:
        return _pdf(path, math)
    if suffix in HTML_SUFFIXES:
        return html_to_markdown(path.read_bytes(), path.name)
    if suffix in OFFICE_SUFFIXES:
        return office_to_markdown(path)
    raise ConversionError(f"unsupported file type: {suffix or '(none)'}")


def url_to_markdown(url: str, timeout: float = 60.0, *, math: bool = False) -> Document:
    """Download a URL and convert it. ``math`` only affects PDF responses."""
    import requests

    with requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout, stream=True) as resp:
        resp.raise_for_status()
        chunks: list[bytes] = []
        size = 0
        for chunk in resp.iter_content(chunk_size=1 << 16):
            size += len(chunk)
            if size > MAX_DOWNLOAD_BYTES:
                raise ConversionError(f"download exceeds {MAX_DOWNLOAD_BYTES // 2**20} MB limit")
            chunks.append(chunk)
        content = b"".join(chunks)
        content_type = resp.headers.get("content-type", "").lower()
        declared_charset = resp.encoding if "charset=" in content_type else None

    if "pdf" in content_type or content.startswith(b"%PDF-"):
        fallback_title = Path(urlparse(url).path).stem or "document"
        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = Path(tmp) / f"{fallback_title}.pdf"
            pdf_path.write_bytes(content)
            return _pdf(pdf_path, math)

    # Without a declared charset let trafilatura sniff the encoding from raw bytes.
    html: str | bytes = content.decode(declared_charset, errors="replace") if declared_charset else content
    return html_to_markdown(html, url)
