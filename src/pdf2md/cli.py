"""Command-line interface: ``pdf2md FILE_OR_URL [...] -o OUTPUT_DIR``."""

from __future__ import annotations

import argparse
import io
import logging
import sys
from collections.abc import Sequence

from pdf2md import __version__
from pdf2md.pipeline import convert_many


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdf2md",
        description="Convert PDFs, web articles and Office documents to Markdown.",
    )
    parser.add_argument("sources", nargs="+", metavar="SOURCE", help="file paths and/or http(s) URLs")
    parser.add_argument(
        "-o", "--output", default="markdown_output", help="output directory (default: %(default)s)"
    )
    parser.add_argument(
        "--math",
        action="store_true",
        help='formula-aware PDF mode: equations become LaTeX (needs: pip install "pdf2md-pipeline[math]")',
    )
    parser.add_argument("--no-zip", action="store_true", help="do not create a ZIP archive")
    parser.add_argument("-q", "--quiet", action="store_true", help="only print errors")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _make_streams_unicode_safe() -> None:
    """Never crash on consoles that cannot encode emoji (e.g. cp1252 on Windows): replace instead."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(errors="replace")


def main(argv: Sequence[str] | None = None) -> int:
    _make_streams_unicode_safe()
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.ERROR if args.quiet else logging.WARNING, format="⚠ %(message)s")

    batch = convert_many(args.sources, args.output, archive=not args.no_zip, math=args.math)
    for r in batch.results:
        if r.ok and not args.quiet:
            print(f"✅ {r.source} -> {r.output}  [{r.converter}]")
        elif not r.ok:
            print(f"❌ {r.source}: {r.error}", file=sys.stderr)
    if not args.quiet:
        print(f"\n{len(batch.succeeded)}/{len(batch.results)} converted", end="")
        print(f" · archive: {batch.archive}" if batch.archive else "")
    return 0 if not batch.failed else 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
