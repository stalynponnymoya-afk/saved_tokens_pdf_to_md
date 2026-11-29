"""Math mode (Docling).

Unit tests use a fake Docling converter so they run in milliseconds with no models.
End-to-end tests are marked ``math`` and run with ``pytest -m math``: they need
``pip install -e ".[math]" matplotlib`` and download about 1 GB of models on first run.
"""

from __future__ import annotations

import sys
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace

import pytest

from pdf2md import colab, convert, converters
from pdf2md.cli import main
from pdf2md.converters import ConversionError, file_to_markdown, tidy_latex, url_to_markdown

FAKE_LATEX = "## Method\n\n$$E = m c ^ { 2 } \\\\$$\n"


class _FakeDocling:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def convert(self, source: str) -> SimpleNamespace:
        self.calls.append(source)
        return SimpleNamespace(document=SimpleNamespace(export_to_markdown=lambda: FAKE_LATEX))


@pytest.fixture
def fake_docling(monkeypatch: pytest.MonkeyPatch) -> _FakeDocling:
    fake = _FakeDocling()
    monkeypatch.setattr(converters, "_docling_converter", lambda: fake)
    return fake


@pytest.fixture
def no_docling(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    converters._docling_converter.cache_clear()
    monkeypatch.setitem(sys.modules, "docling", None)  # makes `import docling...` raise ImportError
    yield
    converters._docling_converter.cache_clear()


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("$$x \\\\$$", "$$x$$"),
        ("$$x \\\\ $$", "$$x$$"),
        ("$$a \\\\ b$$", "$$a \\\\ b$$"),  # inner line breaks are kept
        ("no math", "no math"),
    ],
)
def test_tidy_latex(raw: str, expected: str) -> None:
    assert tidy_latex(raw) == expected


def test_math_mode_uses_docling_for_pdf(fake_docling: _FakeDocling, datasheet_pdf: Path) -> None:
    doc = file_to_markdown(datasheet_pdf, math=True)
    assert doc.converter == "docling"
    assert doc.title == "datasheet"
    assert "$$E = m c ^ { 2 }$$" in doc.markdown
    assert fake_docling.calls == [str(datasheet_pdf)]


def test_default_mode_does_not_touch_docling(fake_docling: _FakeDocling, datasheet_pdf: Path) -> None:
    assert file_to_markdown(datasheet_pdf).converter == "pymupdf4llm"
    assert fake_docling.calls == []


def test_math_mode_ignored_for_html(fake_docling: _FakeDocling, article_html: Path) -> None:
    assert file_to_markdown(article_html, math=True).converter == "trafilatura"
    assert fake_docling.calls == []


def test_math_mode_for_pdf_url(fake_docling: _FakeDocling, http_server: str) -> None:
    assert url_to_markdown(f"{http_server}/datasheet.pdf", math=True).converter == "docling"


def test_math_mode_writes_file(fake_docling: _FakeDocling, datasheet_pdf: Path, tmp_path: Path) -> None:
    result = convert(datasheet_pdf, tmp_path / "out", math=True)
    assert result.converter == "docling"
    assert result.output is not None
    assert "converter: docling" in result.output.read_text(encoding="utf-8")


def test_missing_docling_gives_install_hint(no_docling: None, datasheet_pdf: Path, tmp_path: Path) -> None:
    with pytest.raises(ConversionError, match=r"pdf2md-pipeline\[math\]"):
        file_to_markdown(datasheet_pdf, math=True)
    result = convert(datasheet_pdf, tmp_path / "out", math=True)
    assert result.error is not None
    assert "pip install" in result.error


def test_cli_math_flag(
    fake_docling: _FakeDocling, datasheet_pdf: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main([str(datasheet_pdf), "--math", "-o", str(tmp_path / "out")]) == 0
    assert "[docling]" in capsys.readouterr().out


def test_colab_math_flag(fake_docling: _FakeDocling, datasheet_pdf: Path, tmp_path: Path) -> None:
    downloads: list[str] = []
    rounds = colab.interactive(
        tmp_path,
        ask_again=False,
        math=True,
        upload=lambda: {str(datasheet_pdf): b""},
        download=downloads.append,
    )
    assert rounds[0].succeeded[0].converter == "docling"
    assert "$$" in Path(downloads[0]).read_text(encoding="utf-8")


def test_colab_urls_math_flag(fake_docling: _FakeDocling, http_server: str, tmp_path: Path) -> None:
    batch = colab.convert_urls(f"{http_server}/datasheet.pdf", tmp_path, download=lambda _p: None, math=True)
    assert batch.succeeded[0].converter == "docling"


# --------------------------------------------------------------------------- end-to-end
@pytest.fixture
def equations_pdf(tmp_path: Path) -> Path:
    """A paper-like page with LaTeX-typeset display equations (Computer Modern fonts)."""
    matplotlib = pytest.importorskip("matplotlib")
    matplotlib.use("pdf")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"mathtext.fontset": "cm", "font.family": "serif", "pdf.fonttype": 42})
    fig = plt.figure(figsize=(8.5, 11))
    fig.text(0.1, 0.93, "1. Method", fontsize=15, weight="bold")
    fig.text(0.1, 0.88, "The loss we minimise over the training set is defined below.", fontsize=11)
    fig.text(0.3, 0.82, r"$\mathcal{L}(\theta)=\frac{1}{N}\sum_{i=1}^{N}(y_i-f_\theta(x_i))^2$", fontsize=15)
    fig.text(0.1, 0.75, "The prior density is the normal distribution given here.", fontsize=11)
    fig.text(0.3, 0.68, r"$p(x)=\frac{1}{\sigma\sqrt{2\pi}}\exp(-\frac{(x-\mu)^2}{2\sigma^2})$", fontsize=15)
    fig.text(0.1, 0.61, "Both equations are used throughout the experiments.", fontsize=11)
    path = tmp_path / "equations.pdf"
    fig.savefig(path)
    plt.close(fig)
    return path


@pytest.mark.math
def test_docling_end_to_end_latex(equations_pdf: Path) -> None:
    pytest.importorskip("docling")
    md = file_to_markdown(equations_pdf, math=True).markdown
    compact = md.replace(" ", "")
    assert "$$" in md
    assert "\\frac{1}{N}" in compact
    assert "\\sum_{i=1}^{N}" in compact
    assert "\\sqrt{2\\pi}" in compact
    assert "\\\\$$" not in md


@pytest.mark.math
def test_fast_mode_cannot_read_the_same_equations(equations_pdf: Path) -> None:
    """Documents *why* math mode exists: pymupdf4llm produces no LaTeX."""
    assert "\\frac" not in file_to_markdown(equations_pdf).markdown
