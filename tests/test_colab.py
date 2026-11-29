"""The Colab workflow, driven with fake upload/download/input functions."""

from collections.abc import Callable
from pathlib import Path

import pytest

from pdf2md import colab


def _uploader(*paths: Path) -> Callable[[], dict[str, bytes]]:
    queue = list(paths)

    def upload() -> dict[str, bytes]:
        path = queue.pop(0)
        return {str(path): path.read_bytes()}

    return upload


def test_interactive_converts_repeatedly(
    datasheet_pdf: Path, table_pdf: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    downloads: list[str] = []
    answers = iter(["s", "n"])
    rounds = colab.interactive(
        tmp_path / "conv",
        upload=_uploader(datasheet_pdf, table_pdf),
        download=downloads.append,
        ask=lambda _prompt: next(answers),
    )
    assert len(rounds) == 2
    assert [Path(d).name for d in downloads] == ["datasheet.md", "table.md"]
    assert len({Path(d).parent for d in downloads}) == 2  # one folder per round
    assert "Preview" in capsys.readouterr().out


def test_interactive_single_round(datasheet_pdf: Path, tmp_path: Path) -> None:
    downloads: list[str] = []
    rounds = colab.interactive(
        tmp_path, ask_again=False, upload=_uploader(datasheet_pdf), download=downloads.append
    )
    assert len(rounds) == 1
    assert len(downloads) == 1


def test_multiple_uploads_download_zip(datasheet_pdf: Path, table_pdf: Path, tmp_path: Path) -> None:
    downloads: list[str] = []
    colab.convert_uploads(
        tmp_path,
        upload=lambda: {str(datasheet_pdf): b"", str(table_pdf): b""},
        download=downloads.append,
    )
    assert downloads[0].endswith(".zip")


def test_empty_upload(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert colab.convert_uploads(tmp_path, upload=dict, download=print) is None
    assert "No file uploaded" in capsys.readouterr().out


def test_failed_upload_does_not_download(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    downloads: list[str] = []
    colab.convert_uploads(tmp_path, upload=lambda: {"bad.png": b""}, download=downloads.append)
    assert downloads == []
    assert "❌" in capsys.readouterr().out


def test_scanned_warning_shown(blank_pdf: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    colab.convert_uploads(tmp_path, upload=_uploader(blank_pdf), download=lambda _p: None)
    assert "⚠" in capsys.readouterr().out


def test_convert_urls(http_server: str, tmp_path: Path) -> None:
    downloads: list[str] = []
    batch = colab.convert_urls(
        f"{http_server}/article.html, {http_server}/datasheet.pdf", tmp_path, download=downloads.append
    )
    assert len(batch.succeeded) == 2
    assert downloads[0].endswith(".zip")
