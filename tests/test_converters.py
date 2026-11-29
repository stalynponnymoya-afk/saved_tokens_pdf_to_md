from pathlib import Path

import pytest

from pdf2md import converters
from pdf2md.converters import ConversionError, file_to_markdown, html_to_markdown, url_to_markdown


def test_pdf_keeps_structure(datasheet_pdf: Path) -> None:
    doc = file_to_markdown(datasheet_pdf)
    assert doc.converter == "pymupdf4llm"
    assert "# **Datasheet: Pump XR-200**" in doc.markdown
    assert "## **Maintenance**" in doc.markdown  # second page included
    assert "- Irrigation" in doc.markdown
    assert "**XR-200**" in doc.markdown
    assert doc.warnings == ()


def test_pdf_ruled_table_becomes_markdown_table(table_pdf: Path) -> None:
    md = file_to_markdown(table_pdf).markdown
    assert "|Parameter|Value|Unit|" in md
    assert "|Flow|200|L/min|" in md


def test_pdf_does_not_print_parser_noise(datasheet_pdf: Path, capsys: pytest.CaptureFixture[str]) -> None:
    file_to_markdown(datasheet_pdf)
    assert "Document parser messages" not in capsys.readouterr().out


def test_scanned_pdf_warns(blank_pdf: Path) -> None:
    assert "OCR" in file_to_markdown(blank_pdf).warnings[0]


def test_html_extracts_article_only(article_html: Path) -> None:
    doc = file_to_markdown(article_html)
    assert doc.title == "Solar energy in Ecuador"
    assert "## Advantages" in doc.markdown
    assert "Menu | Home" not in doc.markdown
    assert "©" not in doc.markdown


def test_html_without_content_raises() -> None:
    with pytest.raises(ConversionError, match="no main content"):
        html_to_markdown("<html><body></body></html>", "empty.html")


def test_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        file_to_markdown(tmp_path / "nope.pdf")


def test_unsupported_type_raises(tmp_path: Path) -> None:
    path = tmp_path / "image.png"
    path.write_bytes(b"\x89PNG")
    with pytest.raises(ConversionError, match="unsupported"):
        file_to_markdown(path)


def test_office_docx(tmp_path: Path) -> None:
    docx = pytest.importorskip("docx")
    document = docx.Document()
    document.add_heading("Quarterly report", level=1)
    document.add_paragraph("Revenue grew 12%.")
    path = tmp_path / "report.docx"
    document.save(path)
    doc = file_to_markdown(path)
    assert doc.converter == "markitdown"
    assert "# Quarterly report" in doc.markdown


def test_url_pdf_by_content_type(http_server: str) -> None:
    doc = url_to_markdown(f"{http_server}/datasheet.pdf")
    assert doc.converter == "pymupdf4llm"
    assert "XR-200" in doc.markdown


def test_url_pdf_by_magic_bytes(http_server: str) -> None:
    assert url_to_markdown(f"{http_server}/noext").converter == "pymupdf4llm"


def test_url_html_without_charset_keeps_accents(http_server: str) -> None:
    doc = url_to_markdown(f"{http_server}/article.html")
    assert doc.converter == "trafilatura"
    assert "©" not in doc.markdown
    assert doc.title == "Solar energy in Ecuador"


def test_url_size_limit(http_server: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(converters, "MAX_DOWNLOAD_BYTES", 10)
    with pytest.raises(ConversionError, match="limit"):
        url_to_markdown(f"{http_server}/datasheet.pdf")


def test_url_http_error(http_server: str) -> None:
    import requests

    with pytest.raises(requests.HTTPError):
        url_to_markdown(f"{http_server}/missing")
