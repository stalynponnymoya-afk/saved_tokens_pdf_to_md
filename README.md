<div align="center">

# 📄 → 📝 pdf2md

**Convert PDFs, web articles and Office documents into clean, structured, LLM-ready Markdown.**
Run it in one click on Google Colab, from the command line, or as a Python library.

[![CI](https://github.com/stalynponnymoya-afk/pdf-to-markdown/actions/workflows/ci.yml/badge.svg)](https://github.com/stalynponnymoya-afk/pdf-to-markdown/actions/workflows/ci.yml)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/stalynponnymoya-afk/pdf-to-markdown/blob/main/notebooks/pdf_to_markdown.ipynb)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue)](pyproject.toml)
[![License: AGPL v3](https://img.shields.io/badge/license-AGPL--3.0-green)](LICENSE)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Checked with mypy](https://img.shields.io/badge/mypy-strict-2a6db2)](https://mypy-lang.org/)

</div>

---

## ✨ Features

- **PDF → Markdown** that keeps the structure: headings, **bold**, lists and ruled tables become real Markdown tables.
- **Web article → Markdown**: extracts only the article body and drops menus, footers and ads.
- **Office files** (DOCX, PPTX, XLSX) and local HTML are supported too.
- **Upload → convert → download loop in Colab**: convert as many files as you want without re-running the setup.
- **Batch mode**: one `.md` per source, bundled in a ZIP, and a bad input never stops the batch.
- **Metadata included**: every file starts with YAML front matter (`title`, `source`, `converter`, `converted`).
- **Built-in safeguards**: ASCII-safe file names, no overwrites, a 100 MB download cap, encoding detection, and a warning for scanned PDFs.
- **Production-grade code**: fully typed (`mypy --strict`), linted with Ruff, ≥90 % test coverage, and CI on Python 3.11–3.13.

## 🎓 Why it matters for research

PDFs are made to be printed, not to be worked with. Researchers, students and analysts spend hours copying text out of papers, reports and datasheets, fixing broken line breaks and retyping tables. **pdf2md turns that reading material into plain text that is structured and that you can edit, search and reuse.**

| Research task | How Markdown helps |
|---|---|
| **Literature reviews** | Convert a whole folder of papers in one batch, then search all of them at once with `grep`, VS Code or Obsidian. You no longer open PDFs one by one. |
| **Note-taking and knowledge bases** | The output drops straight into Obsidian, Notion, Logseq, Zotero notes or Jupyter. You can link, highlight and annotate it like any other note. |
| **Working with AI / LLMs** | Clean Markdown is far easier for ChatGPT, Claude or a RAG pipeline to read than raw PDF text. Headings give natural chunk boundaries, tables stay tables, and you spend fewer tokens on layout noise. |
| **Data extraction** | Specification and results tables become real Markdown tables that you can copy into a spreadsheet or parse with pandas, instead of being retyped by hand. |
| **Traceability and citations** | Every file records its `source` and conversion date in the front matter, so each note can be traced back to its original document. |
| **Reproducibility** | Markdown is plain text, so you can put your corpus under Git, diff two versions of a report, and share exactly what you analysed. |
| **Accessibility** | Markdown reflows on any screen, works with screen readers, and is easy to translate or turn into speech, unlike fixed-layout PDFs. |
| **Equal access** | It is free and open source and runs in the browser through Google Colab. You need no installation, no paid converter and no powerful computer, which matters for students and researchers with limited resources. |
| **Privacy** | Documents are processed in your own Colab runtime or on your own machine. They are never uploaded to a third-party conversion website. |

> **In short:** less time formatting and copying, more time reading, analysing and writing.

## 🚀 Quick start

### Option 1: Google Colab (no install)

1. Click **[Open in Colab](https://colab.research.google.com/github/stalynponnymoya-afk/pdf-to-markdown/blob/main/notebooks/pdf_to_markdown.ipynb)**.
2. Run **cell 1** once to install.
3. Run **cell 2**. Click **Choose files**, pick your PDF, and the `.md` downloads automatically.
   Answer `y` to convert another file, or re-run the cell whenever you want.

| Uploaded | You download |
|---|---|
| 1 file | `your-document.md` |
| several files | `<timestamp>.zip` with one `.md` per file |

### Option 2: Command line

```bash
pip install "pdf2md-pipeline @ git+https://github.com/stalynponnymoya-afk/pdf-to-markdown"
```

```bash
pdf2md report.pdf slides.pptx https://example.com/some-article -o output/
```

```text
✅ report.pdf -> output/quarterly-report.md  [pymupdf4llm]
✅ slides.pptx -> output/slides.md  [markitdown]
✅ https://example.com/some-article -> output/some-article.md  [trafilatura]

3/3 converted · archive: output.zip
```

| Flag | Description |
|---|---|
| `-o, --output DIR` | Output directory (default `markdown_output`) |
| `--no-zip` | Do not create `DIR.zip` |
| `-q, --quiet` | Print errors only |
| `--version` | Show version |

The command exits with `0` when every source converted and `1` otherwise, so it works in scripts and CI.

### Option 3: Python API

```python
from pdf2md import convert, convert_many

result = convert("datasheet.pdf", "out/")
print(result.ok, result.output, result.warnings)

batch = convert_many(["a.pdf", "https://example.com/post"], "out/")
print(len(batch.succeeded), batch.archive)  # out.zip
```

## 🧠 How it works

```mermaid
flowchart LR
    A[Source] --> B{Type?}
    B -- ".pdf / PDF URL" --> C[pymupdf4llm]
    B -- ".html / web page" --> D[trafilatura]
    B -- ".docx .pptx .xlsx" --> E[markitdown]
    C & D & E --> F[Clean up + YAML front matter]
    F --> G[".md files"] --> H[ZIP / browser download]
```

URLs are classified by their `Content-Type` header and, as a fallback, by the `%PDF-` magic bytes, so PDF links without a `.pdf` extension still work.

### Why these engines?

Each engine was chosen after a feasibility study. It compared the engines' official technical documentation and ran them on real test documents:

| Engine | Used for | Result in the study | License |
|---|---|---|---|
| [pymupdf4llm](https://pypi.org/project/pymupdf4llm/) | PDF | ✅ Kept headings, bold, lists and ruled tables | AGPL-3.0 |
| [trafilatura](https://pypi.org/project/trafilatura/) | HTML | ✅ Main content only, menus and footers removed | Apache-2.0 |
| [markitdown](https://pypi.org/project/markitdown/) | Office | ✅ DOCX/PPTX/XLSX. ❌ Lost all structure on PDFs, so it is not used for them | MIT |

## 📦 Output format

```markdown
---
title: "Datasheet: Pump XR-200"
source: "datasheet.pdf"
converter: pymupdf4llm
converted: 2026-11-29
---

# **Datasheet: Pump XR-200**

|Parameter|Value|Unit|
|---|---|---|
|Flow|200|L/min|
```

## ⚠️ Known limitations

| Case | Behaviour | Workaround |
|---|---|---|
| **Math formulas** | Simple inline math written with Unicode symbols is kept, but subscripts are flattened (`x ∈ ℝⁿ`, `yi`). Display equations typeset with LaTeX fonts come out garbled. **No LaTeX is produced.** | For math-heavy papers, use a formula-aware engine such as [Docling](https://pypi.org/project/docling/) or [Marker](https://pypi.org/project/marker-pdf/), or the arXiv HTML/LaTeX source |
| Scanned (image-only) PDFs | Converted with a ⚠ *needs OCR* warning | `pip install rapidocr_onnxruntime`; pymupdf4llm uses it when it is installed |
| Tables without ruling lines | Exported as plain text | — |
| Pages behind a login or rendered by JavaScript | May fail or come out empty | Save the page as PDF/HTML and upload it |
| Colab storage | Files under `conversions/` are deleted when the runtime ends | Download them, or mount Google Drive |

## 🛠️ Development

```bash
git clone https://github.com/stalynponnymoya-afk/pdf-to-markdown && cd pdf-to-markdown
```

```bash
pip install -e ".[dev]" && pre-commit install
```

```bash
make check   # ruff + mypy --strict + pytest with coverage
```

The test suite generates its PDFs, HTML and DOCX fixtures on the fly and serves them from a local HTTP server, so it needs no binary files and no internet access.

```text
src/pdf2md/
├── converters.py   # one function per format: PDF, HTML, Office, URL
├── pipeline.py     # convert() / convert_many(): files, front matter, ZIP
├── colab.py        # upload → convert → download loop (I/O injectable for tests)
├── cli.py          # `pdf2md` command
├── models.py       # Document, ConversionResult, BatchResult
└── utils.py        # slugify, front matter, cleanup
notebooks/pdf_to_markdown.ipynb   # Colab notebook
tests/                            # pytest suite (unit + integration)
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow and [CHANGELOG.md](CHANGELOG.md) for release notes.

## 📜 License

Distributed under the **GNU AGPL-3.0-or-later**, see [LICENSE](LICENSE).
The PDF engine, PyMuPDF, is AGPL-licensed, and this project uses the same license to stay compatible.
To use it in closed-source software, obtain a commercial PyMuPDF license from [Artifex](https://artifex.com/licensing).
