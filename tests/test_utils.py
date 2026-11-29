import datetime as dt
from pathlib import Path

import pytest

from pdf2md.utils import clean_markdown, front_matter, is_url, slugify, unique_path


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Energía Solar en Ecuador", "energia-solar-en-ecuador"),
        ("  Hello,   World!  ", "hello-world"),
        ("file_name--v2", "file-name-v2"),
        ("¿¡!?", "document"),
        ("", "document"),
    ],
)
def test_slugify(text: str, expected: str) -> None:
    assert slugify(text) == expected


def test_slugify_truncates() -> None:
    assert len(slugify("a" * 500)) == 80


def test_front_matter_escapes_quotes() -> None:
    fm = front_matter('Say "hi"', "x.pdf", "pymupdf4llm", today=dt.date(2026, 1, 2))
    expected = (
        '---\ntitle: "Say \\"hi\\""\nsource: "x.pdf"\nconverter: pymupdf4llm\nconverted: 2026-01-02\n---\n\n'
    )
    assert fm == expected


def test_clean_markdown_removes_noise_and_blank_runs() -> None:
    raw = "=== Document parser messages ===\nWarning: RapidOCR is missing.\n# Title  \n\n\n\nBody\t\n"
    assert clean_markdown(raw) == "# Title\n\nBody\n"


def test_unique_path(tmp_path: Path) -> None:
    first = unique_path(tmp_path, "doc")
    first.touch()
    second = unique_path(tmp_path, "doc")
    second.touch()
    assert (first.name, second.name, unique_path(tmp_path, "doc").name) == ("doc.md", "doc-2.md", "doc-3.md")


@pytest.mark.parametrize(("value", "expected"), [("https://a.b", True), ("HTTP://a", True), ("a.pdf", False)])
def test_is_url(value: str, expected: bool) -> None:
    assert is_url(value) is expected
