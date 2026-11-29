import os
import subprocess
import sys
from pathlib import Path

import pytest

from pdf2md import __version__
from pdf2md.cli import main


def test_cli_success(datasheet_pdf: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(datasheet_pdf), "-o", str(tmp_path / "out")]) == 0
    out = capsys.readouterr().out
    assert "✅" in out
    assert "1/1 converted" in out
    assert (tmp_path / "out.zip").exists()


def test_cli_partial_failure_exit_code(
    datasheet_pdf: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert (
        main([str(datasheet_pdf), str(tmp_path / "missing.pdf"), "-o", str(tmp_path / "o"), "--no-zip"]) == 1
    )
    captured = capsys.readouterr()
    assert "❌" in captured.err
    assert not (tmp_path / "o.zip").exists()


def test_cli_quiet(datasheet_pdf: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(datasheet_pdf), "-o", str(tmp_path / "out"), "-q"]) == 0
    assert capsys.readouterr().out == ""


def test_cli_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        main(["--version"])
    assert __version__ in capsys.readouterr().out


def test_cli_fresh_process_prints_no_parser_noise(datasheet_pdf: Path, tmp_path: Path) -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "pdf2md.cli", str(datasheet_pdf), "-o", str(tmp_path / "out")],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},  # Windows would default to cp1252
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert "Document parser messages" not in proc.stdout + proc.stderr


def test_cli_does_not_crash_on_non_utf8_console(datasheet_pdf: Path, tmp_path: Path) -> None:
    """Windows consoles often use cp1252, which cannot encode the ✅ / ❌ status icons."""
    proc = subprocess.run(
        [sys.executable, "-m", "pdf2md.cli", str(datasheet_pdf), "-o", str(tmp_path / "out")],
        capture_output=True,
        env={**os.environ, "PYTHONIOENCODING": "cp1252"},
        check=False,
    )
    assert proc.returncode == 0, proc.stderr.decode("cp1252", "replace")
    assert b"1/1 converted" in proc.stdout
