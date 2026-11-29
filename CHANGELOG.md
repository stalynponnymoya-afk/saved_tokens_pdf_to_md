# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [1.1.1] - 2026-11-29

### Fixed
- DOCX conversion failed on fresh installs because lxml 6.2.0 breaks markitdown's DOCX reader.
  The dependency is now capped at `lxml<6.2`.
- The CLI crashed with `UnicodeEncodeError` on consoles that cannot print emoji, such as Windows cp1252.
  Unsupported characters are now replaced.

## [1.1.0] - 2026-11-29

### Added
- **Math mode** (`--math`, `math=True`, and `MATH_MODE` in Colab): PDFs are converted with Docling and its
  CodeFormula model, so display equations are exported as LaTeX `$$…$$` blocks.
- Optional `[math]` extra (`pip install "pdf2md-pipeline[math]"`), with a clear install hint when it is missing.
- End-to-end tests for math mode (`pytest -m math`) and a dedicated CI job with a Hugging Face model cache.

### Changed
- README: research-impact section, math-mode benchmark and an updated limitations table.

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
