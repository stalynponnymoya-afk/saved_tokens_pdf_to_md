"""Fixtures that generate realistic test documents on the fly (no binary files in git)."""

from __future__ import annotations

import http.server
import threading
from collections.abc import Iterator
from functools import partial
from pathlib import Path
from typing import ClassVar

import pymupdf
import pytest

ARTICLE_HTML = """<html><head><title>Solar energy in Ecuador</title></head><body>
<nav>Menu | Home | Contact</nav>
<article><h1>Solar energy in Ecuador</h1>
<p>Solar power is growing quickly in the Andean region thanks to its very high irradiance levels.</p>
<h2>Advantages</h2>
<p>It cuts operating costs and carbon emissions significantly for small and medium businesses.</p>
<ul><li>Low maintenance</li><li>Scalable</li></ul></article>
<footer>© 2026 Some Site</footer></body></html>"""


@pytest.fixture
def datasheet_pdf(tmp_path: Path) -> Path:
    """Two-page datasheet with headings, bold text and a bullet list."""
    doc = pymupdf.open()
    doc.new_page().insert_htmlbox(
        pymupdf.Rect(50, 50, 550, 800),
        "<h1>Datasheet: Pump XR-200</h1><p>The <b>XR-200</b> pump is built for industrial use.</p>"
        "<h2>Applications</h2><ul><li>Irrigation</li><li>Mining</li></ul>",
    )
    doc.new_page().insert_htmlbox(
        pymupdf.Rect(50, 50, 550, 800), "<h2>Maintenance</h2><p>Inspect the seals every 500 hours.</p>"
    )
    path = tmp_path / "datasheet.pdf"
    doc.save(path)
    return path


@pytest.fixture
def table_pdf(tmp_path: Path) -> Path:
    """A ruled specification table, the typical layout of technical datasheets."""
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((50, 60), "Specifications", fontsize=16)
    rows = [["Parameter", "Value", "Unit"], ["Flow", "200", "L/min"], ["Pressure", "6", "bar"]]
    for i, row in enumerate(rows):
        for j, cell in enumerate(row):
            rect = pymupdf.Rect(50 + j * 150, 80 + i * 22, 200 + j * 150, 102 + i * 22)
            page.draw_rect(rect, color=(0, 0, 0), width=0.8)
            page.insert_text((rect.x0 + 5, rect.y1 - 7), cell, fontsize=10)
    path = tmp_path / "table.pdf"
    doc.save(path)
    return path


@pytest.fixture
def blank_pdf(tmp_path: Path) -> Path:
    """Image-only / scanned-like PDF: pages without extractable text."""
    doc = pymupdf.open()
    doc.new_page()
    doc.new_page()
    path = tmp_path / "scanned.pdf"
    doc.save(path)
    return path


@pytest.fixture
def article_html(tmp_path: Path) -> Path:
    path = tmp_path / "article.html"
    path.write_text(ARTICLE_HTML, encoding="utf-8")
    return path


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map: ClassVar[dict[str, str]] = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".html": "text/html",
    }

    def log_message(self, *args: object) -> None:
        pass


@pytest.fixture
def http_server(
    tmp_path: Path, datasheet_pdf: Path, article_html: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[str]:
    """Serve the fixtures over HTTP. ``.html`` is sent WITHOUT a charset on purpose."""
    for var in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    (tmp_path / "noext").write_bytes(datasheet_pdf.read_bytes())  # PDF detected by magic bytes
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(_QuietHandler, directory=tmp_path))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
