"""PrivatePDF – A privacy-conscious PDF processing library."""

from .exceptions import (
    EncryptedPDFError,
    InvalidPDFError,
    PDFValidationError,
    PrivatePDFError,
)
from .extract import extract_pages
from .merge import merge_pdfs
from .reorder import reorder_pages
from .rotate import rotate_pages
from .split import split_pdf

__all__ = [
    "merge_pdfs",
    "split_pdf",
    "extract_pages",
    "rotate_pages",
    "reorder_pages",
    "PrivatePDFError",
    "PDFValidationError",
    "InvalidPDFError",
    "EncryptedPDFError",
]
