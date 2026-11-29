"""pdf2md — convert PDFs, web articles and Office documents to clean Markdown."""

from importlib.metadata import PackageNotFoundError, version

from pdf2md.models import BatchResult, ConversionResult, Document
from pdf2md.pipeline import convert, convert_many

try:
    __version__ = version("pdf2md-pipeline")
except PackageNotFoundError:  # pragma: no cover - running from a source checkout
    __version__ = "0.0.0"

__all__ = [
    "BatchResult",
    "ConversionResult",
    "Document",
    "__version__",
    "convert",
    "convert_many",
]
