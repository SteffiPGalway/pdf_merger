class PrivatePDFError(Exception):
    """Base exception for all PrivatePDF-specific errors."""


class PDFValidationError(PrivatePDFError):
    """Base exception for PDF validation errors."""


class InvalidPDFError(PDFValidationError):
    """Raised when a PDF document is invalid or unprocessable."""


class EncryptedPDFError(PDFValidationError):
    """Raised when a PDF document is encrypted."""
