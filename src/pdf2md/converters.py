"""Format-specific converters.

Engine choice (benchmarked during the feasibility study):

* PDF              -> ``pymupdf4llm``  keeps headings, bold, lists and ruled tables
* HTML / web pages -> ``trafilatura``  extracts the main article, drops nav/footer/ads
* DOCX/PPTX/XLSX   -> ``markitdown``   fallback for Office and other formats
"""

from __future__ import annotations

import contextlib
import functools
import io
import logging
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from pdf2md.models import Document

USER_AGENT = "Mozilla/5.0 (compatible; pdf2md/1.0; +https://github.com)"
MAX_DOWNLOAD_BYTES = 100 * 1024 * 1024  # 100 MB
MIN_CHARS_PER_PAGE = 20  # below this a PDF is most likely scanned (image-only)

PDF_SUFFIXES = frozenset({".pdf"})
HTML_SUFFIXES = frozenset({".html", ".htm"})
OFFICE_SUFFIXES = frozenset({".docx", ".pptx", ".xlsx", ".xls", ".epub", ".csv", ".json", ".xml"})
SUPPORTED_SUFFIXES = PDF_SUFFIXES | HTML_SUFFIXES | OFFICE_SUFFIXES


class ConversionError(RuntimeError):
    """Raised when a source cannot be converted."""


@functools.cache
def _route_pymupdf_messages_to_logging() -> None:
    """Send PyMuPDF/pymupdf4llm diagnostics to the ``pymupdf`` logger (DEBUG) instead of stdout."""
    import pymupdf

    pymupdf.set_messages(  # type: ignore[no-untyped-call]
        pylogging=True, pylogging_name="pymupdf", pylogging_level=logging.DEBUG
    )


def pdf_to_markdown(path: Path) -> Document:
    import pymupdf

    with pymupdf.open(path) as doc:  # type: ignore[no-untyped-call]
        pages = doc.page_count
        title = ((doc.metadata or {}).get("title") or "").strip() or path.stem
    import pymupdf4llm

    _route_pymupdf_messages_to_logging()
    with contextlib.redirect_stdout(io.StringIO()):  # it also emits stray print() calls
        markdown = pymupdf4llm.to_markdown(str(path))

    warnings: list[str] = []
    text_chars = len("".join(markdown.split()))
    if text_chars < MIN_CHARS_PER_PAGE * max(pages, 1):
        warnings.append(
            f"Very little extractable text ({text_chars} chars / {pages} pages): "
            "the PDF is probably scanned and needs OCR."
        )
    return Document(title=title, markdown=markdown, converter="pymupdf4llm", warnings=tuple(warnings))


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


def file_to_markdown(path: Path) -> Document:
    if not path.is_file():
        raise FileNotFoundError(f"file not found: {path}")
    suffix = path.suffix.lower()
    if suffix in PDF_SUFFIXES:
        return pdf_to_markdown(path)
    if suffix in HTML_SUFFIXES:
        return html_to_markdown(path.read_bytes(), path.name)
    if suffix in OFFICE_SUFFIXES:
        return office_to_markdown(path)
    raise ConversionError(f"unsupported file type: {suffix or '(none)'}")


def url_to_markdown(url: str, timeout: float = 60.0) -> Document:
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
            return pdf_to_markdown(pdf_path)

    # Without a declared charset let trafilatura sniff the encoding from raw bytes.
    html: str | bytes = content.decode(declared_charset, errors="replace") if declared_charset else content
    return html_to_markdown(html, url)
