import privatepdf
from privatepdf.exceptions import (
    EncryptedPDFError,
    InvalidPDFError,
    PDFValidationError,
    PrivatePDFError,
)
from privatepdf.extract import extract_pages
from privatepdf.merge import merge_pdfs
from privatepdf.reorder import reorder_pages
from privatepdf.rotate import rotate_pages
from privatepdf.split import split_pdf


def test_public_api_exports() -> None:
    expected_exports = {
        "merge_pdfs",
        "split_pdf",
        "extract_pages",
        "rotate_pages",
        "reorder_pages",
        "EncryptedPDFError",
        "InvalidPDFError",
        "PDFValidationError",
        "PrivatePDFError",
    }

    assert set(privatepdf.__all__) == expected_exports


def test_public_api_functions() -> None:
    assert privatepdf.merge_pdfs is merge_pdfs
    assert privatepdf.split_pdf is split_pdf
    assert privatepdf.extract_pages is extract_pages
    assert privatepdf.rotate_pages is rotate_pages
    assert privatepdf.reorder_pages is reorder_pages


def test_public_api_exceptions() -> None:
    assert privatepdf.EncryptedPDFError is EncryptedPDFError
    assert privatepdf.InvalidPDFError is InvalidPDFError
    assert privatepdf.PDFValidationError is PDFValidationError
    assert privatepdf.PrivatePDFError is PrivatePDFError
