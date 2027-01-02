import pytest

from privatepdf.exceptions import (
    EncryptedPDFError,
    InvalidPDFError,
    PDFValidationError,
    PrivatePDFError,
)


def test_privatepdf_error_inherits_from_exception():
    assert issubclass(PrivatePDFError, Exception)


@pytest.mark.parametrize(
    "child_class, parent_class",
    [
        (PDFValidationError, PrivatePDFError),
        (InvalidPDFError, PDFValidationError),
        (EncryptedPDFError, PDFValidationError),
    ],
)
def test_pdf_exception_inheritance(child_class, parent_class):
    assert issubclass(child_class, parent_class)


@pytest.mark.parametrize(
    "exception_class",
    [
        InvalidPDFError,
        EncryptedPDFError,
    ],
)
def test_pdf_validation_error_catches_specific_exceptions(exception_class):
    with pytest.raises(PDFValidationError, match=r"^PDF validation failed\.$"):
        raise exception_class("PDF validation failed.")
