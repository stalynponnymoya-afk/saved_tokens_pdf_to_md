"""Generate notebooks/pdf_to_markdown.ipynb (single source of truth for the notebook).

Usage:  python scripts/build_notebook.py          # write
        python scripts/build_notebook.py --check  # CI: fail if the committed notebook is stale
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = "stalynponnymoya-afk/saved_tokens_pdf_to_md"
TARGET = Path(__file__).resolve().parent.parent / "notebooks" / "pdf_to_markdown.ipynb"


def md(text: str) -> dict[str, object]:
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)}


def code(text: str) -> dict[str, object]:
    return {
        "cell_type": "code",
        "metadata": {"cellView": "form"},
        "execution_count": None,
        "outputs": [],
        "source": text.strip("\n").splitlines(keepends=True),
    }


CELLS = [
    md(f"""
# 📄 → 📝 PDF to Markdown

Convert **PDFs**, **web articles** and **Office documents** to clean Markdown, then download the result.

1. Run **cell 1** once to install the converter.
2. Run **cell 2**: upload a file, it is converted and the `.md` downloads automatically.
   Answer `y` to convert another one, or re-run the cell whenever you want.
3. **Cell 3** (optional) converts from URLs.

**Papers with equations?** Tick `MATH_SUPPORT` in cell 1 and `MATH_MODE` in cell 2:
formulas are exported as LaTeX (`$$\\frac{{a}}{{b}}$$`). This is slower, so for speed enable a GPU
under *Runtime → Change runtime type*. The first run downloads about 1 GB of models.

[Project on GitHub](https://github.com/{REPO})
"""),
    code(f"""
#@title 1. Install (run once)
MATH_SUPPORT = False  #@param {{type:"boolean"}}

package = "pdf2md-pipeline[math]" if MATH_SUPPORT else "pdf2md-pipeline"
!pip install -q "{{package}} @ git+https://github.com/{REPO}"
import pdf2md
print("pdf2md", pdf2md.__version__, "ready ✅")
"""),
    code("""
#@title 2. 📤 Upload → convert → download  (re-run as many times as you like)
ASK_FOR_ANOTHER = True  #@param {type:"boolean"}
MATH_MODE = False  #@param {type:"boolean"}

from pdf2md.colab import interactive
interactive(ask_again=ASK_FOR_ANOTHER, math=MATH_MODE)
"""),
    code("""
#@title 3. (Optional) Convert from URLs — articles or PDF links, separated by spaces or commas
URLS = "https://arxiv.org/pdf/1706.03762"  #@param {type:"string"}
MATH_MODE = False  #@param {type:"boolean"}

from pdf2md.colab import convert_urls
convert_urls(URLS, math=MATH_MODE)
"""),
    md("""
### Notes
- Files are also kept under `conversions/` in the Colab file panel (📁 icon), one folder per run.
  They are deleted when the runtime ends.
- If the browser blocks repeated downloads, allow multiple downloads for `colab.research.google.com`.
- Scanned PDFs (images only) are flagged with ⚠: they need OCR (`!pip install rapidocr_onnxruntime`).
"""),
]


def render() -> str:
    notebook = {
        "cells": CELLS,
        "metadata": {
            "colab": {"provenance": [], "name": "pdf_to_markdown.ipynb"},
            "kernelspec": {"name": "python3", "display_name": "Python 3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 0,
    }
    return json.dumps(notebook, ensure_ascii=False, indent=1) + "\n"


def main() -> int:
    content = render()
    if "--check" in sys.argv:
        if not TARGET.exists() or TARGET.read_text(encoding="utf-8") != content:
            print(f"{TARGET} is out of date: run `python scripts/build_notebook.py`", file=sys.stderr)
            return 1
        print("notebook up to date")
        return 0
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(content, encoding="utf-8")
    print(f"wrote {TARGET}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
