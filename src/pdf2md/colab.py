"""Google Colab helpers: upload -> convert -> download, as many times as you like.

The I/O functions are injectable so the workflow is fully testable outside Colab.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any

from pdf2md.models import BatchResult
from pdf2md.pipeline import convert_many

UploadFn = Callable[[], dict[str, bytes]]
DownloadFn = Callable[[str], None]
AskFn = Callable[[str], str]

YES = frozenset({"y", "yes", "s", "si", "sí"})
PREVIEW_CHARS = 1500


def _colab_files() -> Any:  # pragma: no cover - only available inside Colab
    from google.colab import files

    return files


def _run_dir(root: Path, prefix: str = "") -> Path:
    return root / f"{prefix}{dt.datetime.now():%Y%m%d_%H%M%S_%f}"


def _report_and_download(batch: BatchResult, download: DownloadFn, preview: bool) -> BatchResult:
    for r in batch.results:
        print(f"✅ {r.source} -> {r.output.name}" if r.ok and r.output else f"❌ {r.source}: {r.error}")
        for w in r.warnings:
            print(f"   ⚠ {w}")
    target = batch.download_path
    if target is None:
        print("No file could be converted.")
        return batch
    first = batch.succeeded[0].output
    if preview and first is not None:
        print(f"\n--- Preview: {first.name} ---\n{first.read_text(encoding='utf-8')[:PREVIEW_CHARS]}")
    download(str(target))
    return batch


def convert_uploads(
    output_root: str | Path = "conversions",
    *,
    upload: UploadFn | None = None,
    download: DownloadFn | None = None,
    preview: bool = True,
    math: bool = False,
) -> BatchResult | None:
    """Ask for one or more files, convert them and trigger the browser download once.

    ``math=True`` converts PDFs with Docling so equations come out as LaTeX.
    """
    if upload is None or download is None:
        files = _colab_files()
        upload = upload or files.upload
        download = download or files.download
    print("Select one or more files (PDF, DOCX, PPTX, XLSX, HTML):")
    uploaded = upload()
    if not uploaded:
        print("No file uploaded.")
        return None
    batch = convert_many(list(uploaded), _run_dir(Path(output_root)), math=math)
    return _report_and_download(batch, download, preview)


def interactive(
    output_root: str | Path = "conversions",
    *,
    ask_again: bool = True,
    upload: UploadFn | None = None,
    download: DownloadFn | None = None,
    ask: AskFn = input,
    math: bool = False,
) -> list[BatchResult]:
    """Upload -> convert -> download loop. Answer ``y`` to convert another file."""
    rounds: list[BatchResult] = []
    while True:
        batch = convert_uploads(output_root, upload=upload, download=download, math=math)
        if batch is not None:
            rounds.append(batch)
        if not ask_again or ask("\nConvert another file? (y/n): ").strip().lower() not in YES:
            print("Done. Re-run this cell to convert more files.")
            return rounds


def convert_urls(
    urls: str | Iterable[str],
    output_root: str | Path = "conversions",
    *,
    download: DownloadFn | None = None,
    math: bool = False,
) -> BatchResult:
    """Convert web articles / PDF links and download the result."""
    if isinstance(urls, str):
        urls = urls.replace(",", " ").split()
    if download is None:
        download = _colab_files().download
    batch = convert_many(
        [u.strip() for u in urls if u.strip()], _run_dir(Path(output_root), "url_"), math=math
    )
    return _report_and_download(batch, download, preview=False)
