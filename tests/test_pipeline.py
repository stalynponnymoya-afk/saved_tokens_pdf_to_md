import zipfile
from pathlib import Path

from pdf2md import convert, convert_many


def test_convert_writes_front_matter(datasheet_pdf: Path, tmp_path: Path) -> None:
    result = convert(datasheet_pdf, tmp_path / "out")
    assert result.ok
    assert result.output is not None
    text = result.output.read_text(encoding="utf-8")
    assert text.startswith('---\ntitle: "datasheet"\n')
    assert "converter: pymupdf4llm" in text


def test_convert_ascii_filename(article_html: Path, tmp_path: Path) -> None:
    (tmp_path / "a.html").write_text(
        article_html.read_text(encoding="utf-8").replace("Solar energy", "Energía solar"), encoding="utf-8"
    )
    result = convert(tmp_path / "a.html", tmp_path / "out")
    assert result.output is not None
    assert result.output.name == "energia-solar-in-ecuador.md"


def test_convert_failure_is_reported(tmp_path: Path) -> None:
    result = convert(tmp_path / "nope.pdf", tmp_path / "out")
    assert not result.ok
    assert result.error is not None
    assert result.error.startswith("FileNotFoundError")


def test_convert_same_title_twice_does_not_overwrite(datasheet_pdf: Path, tmp_path: Path) -> None:
    a = convert(datasheet_pdf, tmp_path / "out")
    b = convert(datasheet_pdf, tmp_path / "out")
    assert a.output is not None
    assert b.output is not None
    assert (a.output.name, b.output.name) == ("datasheet.md", "datasheet-2.md")


def test_convert_many_creates_zip_and_continues_on_error(
    datasheet_pdf: Path, table_pdf: Path, tmp_path: Path
) -> None:
    batch = convert_many([datasheet_pdf, tmp_path / "missing.pdf", table_pdf], tmp_path / "out")
    assert len(batch.succeeded) == 2
    assert len(batch.failed) == 1
    assert batch.archive is not None
    assert batch.download_path == batch.archive
    with zipfile.ZipFile(batch.archive) as zf:
        assert sorted(zf.namelist()) == ["datasheet.md", "table.md"]


def test_single_success_downloads_markdown(datasheet_pdf: Path, tmp_path: Path) -> None:
    batch = convert_many([datasheet_pdf], tmp_path / "out")
    assert batch.download_path == batch.succeeded[0].output


def test_all_failures(tmp_path: Path) -> None:
    batch = convert_many([tmp_path / "x.pdf"], tmp_path / "out")
    assert batch.archive is None
    assert batch.download_path is None


def test_no_zip(datasheet_pdf: Path, tmp_path: Path) -> None:
    assert convert_many([datasheet_pdf], tmp_path / "out", archive=False).archive is None


def test_scanned_warning_propagates(blank_pdf: Path, tmp_path: Path) -> None:
    assert convert(blank_pdf, tmp_path / "out").warnings
