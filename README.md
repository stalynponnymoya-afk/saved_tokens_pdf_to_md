<div align="center">

# 📄 → 📝 pdf2md

**Convert PDFs, web articles and Office documents into clean, structured, LLM-ready Markdown.**
Run it in one click on Google Colab, from the command line, or as a Python library.

[![CI](https://github.com/stalynponnymoya-afk/saved_tokens_pdf_to_md/actions/workflows/ci.yml/badge.svg)](https://github.com/stalynponnymoya-afk/saved_tokens_pdf_to_md/actions/workflows/ci.yml)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/stalynponnymoya-afk/saved_tokens_pdf_to_md/blob/main/notebooks/pdf_to_markdown.ipynb)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue)](pyproject.toml)
[![License: AGPL v3](https://img.shields.io/badge/license-AGPL--3.0-green)](LICENSE)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Checked with mypy](https://img.shields.io/badge/mypy-strict-2a6db2)](https://mypy-lang.org/)

</div>

---

## ✨ Features

- **PDF → Markdown** that keeps the structure: headings, **bold**, lists and ruled tables become real Markdown tables.
- **Web article → Markdown**: extracts only the article body and drops menus, footers and ads.
- **Math mode (`--math`)**: equations in scientific papers are exported as **LaTeX** (`$$\frac{1}{N}\sum_i …$$`), so they render in Obsidian, Jupyter, GitHub and any MathJax/KaTeX viewer.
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

1. Click **[Open in Colab](https://colab.research.google.com/github/stalynponnymoya-afk/saved_tokens_pdf_to_md/blob/main/notebooks/pdf_to_markdown.ipynb)**.
2. Run **cell 1** once to install.
3. Run **cell 2**. Click **Choose files**, pick your PDF, and the `.md` downloads automatically.
   Answer `y` to convert another file, or re-run the cell whenever you want.
4. **Papers with equations?** Tick `MATH_SUPPORT` in cell 1 and `MATH_MODE` in cell 2.
   For speed, enable a GPU first under *Runtime → Change runtime type*.

| Uploaded | You download |
|---|---|
| 1 file | `your-document.md` |
| several files | `<timestamp>.zip` with one `.md` per file |

### Option 2: Command line

```bash
pip install "pdf2md-pipeline @ git+https://github.com/stalynponnymoya-afk/saved_tokens_pdf_to_md"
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
| `--math` | Formula-aware PDF mode: equations become LaTeX ([details](#-math-mode-equations--latex)) |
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

paper = convert("paper.pdf", "out/", math=True)  # equations -> LaTeX
```

## ∑ Math mode: equations → LaTeX

By default PDFs go through **pymupdf4llm**, which is fast and needs no models, but it cannot read equations typeset in LaTeX fonts.
`--math` switches PDFs to **[Docling](https://pypi.org/project/docling/)** with its *CodeFormula* model, which recognises each display equation and writes it as LaTeX.

```bash
pip install "pdf2md-pipeline[math] @ git+https://github.com/stalynponnymoya-afk/saved_tokens_pdf_to_md"
```

```bash
pdf2md --math paper.pdf -o output/
```

Here is the same equation from a test paper converted both ways:

| | Output |
|---|---|
| **Original** | ℒ(θ) = 1/N ∑ᵢ₌₁ᴺ (yᵢ − f_θ(xᵢ))² + λ‖θ‖₂² |
| Default mode (pymupdf4llm) | `L(µ) = N 1 X(yi ¡ fµ(xi)) 2 + ¸kµk 2 2 (1)` ❌ |
| **`--math` (Docling)** | `$$\mathcal { L } ( \theta ) = \frac { 1 } { N } \sum _ { i = 1 } ^ { N } ( y _ { i } - f _ { \theta } ( x _ { i } ) ) ^ { 2 } + \lambda \| \theta \| _ { 2 } ^ { 2 }$$` ✅ |

| | Default | `--math` |
|---|---|---|
| Display equations | ❌ garbled | ✅ LaTeX `$$…$$` |
| Speed (measured on CPU) | < 1 s per document | ~10–12 s per page (much faster on a GPU, which is used automatically) |
| First run | nothing to download | downloads ~1 GB of models from Hugging Face |
| Extra install | — | `[math]` extra (Docling + PyTorch, which is already on Colab) |

**Use `--math` for papers, theses and textbooks with equations, and keep the default for everything else.**
`--math` only changes how PDFs are converted: HTML and Office files are handled the same way in both modes.

## 🧠 How it works

```mermaid
flowchart LR
    A[Source] --> B{Type?}
    B -- ".pdf / PDF URL" --> C[pymupdf4llm]
    B -- "PDF + --math" --> M[Docling + CodeFormula]
    B -- ".html / web page" --> D[trafilatura]
    B -- ".docx .pptx .xlsx" --> E[markitdown]
    C & M & D & E --> F[Clean up + YAML front matter]
    F --> G[".md files"] --> H[ZIP / browser download]
```

URLs are classified by their `Content-Type` header and, as a fallback, by the `%PDF-` magic bytes, so PDF links without a `.pdf` extension still work.

### Why these engines?

Each engine was chosen after a feasibility study. It compared the engines' official technical documentation and ran them on real test documents:

| Engine | Used for | Result in the study | License |
|---|---|---|---|
| [pymupdf4llm](https://pypi.org/project/pymupdf4llm/) | PDF | ✅ Kept headings, bold, lists and ruled tables | AGPL-3.0 |
| [trafilatura](https://pypi.org/project/trafilatura/) | HTML | ✅ Main content only, menus and footers removed | Apache-2.0 |
| [docling](https://pypi.org/project/docling/) | PDF with `--math` | ✅ Exact LaTeX for every display equation in a paper-like test PDF | MIT |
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
| **Math formulas** | In default mode equations come out garbled. Even with `--math`, *inline* math inside a sentence stays plain text and subscripts are flattened (`yi`), and equation numbers such as `(1)` are dropped | Use `--math` for papers. For a perfect result on arXiv, download the LaTeX source |
| Scanned (image-only) PDFs | Converted with a ⚠ *needs OCR* warning | `pip install rapidocr_onnxruntime`; pymupdf4llm uses it when it is installed |
| Tables without ruling lines | Exported as plain text | — |
| Pages behind a login or rendered by JavaScript | May fail or come out empty | Save the page as PDF/HTML and upload it |
| Colab storage | Files under `conversions/` are deleted when the runtime ends | Download them, or mount Google Drive |

## 🛠️ Development

```bash
git clone https://github.com/stalynponnymoya-afk/saved_tokens_pdf_to_md && cd saved_tokens_pdf_to_md
```

```bash
pip install -e ".[dev]" && pre-commit install
```

```bash
make check   # ruff + mypy --strict + pytest with coverage
```

The test suite generates its PDFs, HTML and DOCX fixtures on the fly and serves them from a local HTTP server, so it needs no binary files and no internet access.

The Docling end-to-end tests are opt-in because they download about 1 GB of models:

```bash
pip install -e ".[dev,math]" matplotlib && pytest -m math
```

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
