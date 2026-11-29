# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-11-29

### Added
- PDF → Markdown with `pymupdf4llm`, keeping headings, bold, lists and ruled tables.
- Web article → Markdown with `trafilatura`, which extracts the main content only.
- DOCX / PPTX / XLSX → Markdown with `markitdown`.
- URL input with PDF detection by `Content-Type` or magic bytes, a 100 MB cap and charset sniffing.
- YAML front matter, ASCII-safe file names, no-overwrite naming and ZIP bundling.
- Warning for scanned (image-only) PDFs.
- `pdf2md` CLI that exits non-zero on failure.
- Colab notebook with a repeatable upload → convert → download loop.
- Test suite with generated fixtures, CI on Python 3.11–3.13 (Linux, Windows, macOS).
