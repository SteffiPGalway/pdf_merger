import logging
from collections.abc import Sequence
from pathlib import Path

from pypdf import PdfWriter

from privatepdf._validation import (
    validate_input_file,
    validate_input_protection,
    validate_overwrite,
    validate_page_range,
    validate_pdf_content,
)

logger = logging.getLogger(__name__)


def reorder_pages(
    input_file: Path,
    output_file: Path,
    page_order: Sequence[int],
    *,
    overwrite: bool = False,
) -> None:
    """Reorder the pages of a PDF document.

    Use one-based page numbering and preserve the original page
    count. Each original page must appear exactly once in the
    requested page order.

    Args:
        input_file: Path to the source PDF document.
        output_file: Path to the generated PDF document.
        page_order: Sequence of one-based page numbers defining
            the new page order.
        overwrite: Whether to allow overwriting an existing output file.
            Defaults to False.

    Raises:
        ValueError: If the page order is incomplete, contains
            duplicate or invalid page numbers, or the output
            refers to the input file.
        FileExistsError: If the output file exists and overwriting
            is not allowed.
        FileNotFoundError: If the input file does not exist.
        IsADirectoryError: If the input path is a directory.
        PermissionError: If the required file access is denied.
        InvalidPDFError: If the input file is not a regular file,
            is empty, or contains an invalid or unprocessable PDF.
        EncryptedPDFError: If the input PDF is encrypted.
    """

    validate_input_file(input_file)
    reader = validate_pdf_content(input_file)

    try:
        total_pages = len(reader.pages)

        # Validate page order
        if len(page_order) != total_pages:
            raise ValueError("All pages must be included.")

        validate_page_range(page_order, total_pages)

        if len(page_order) != len(set(page_order)):
            raise ValueError("Duplicate page numbers are not allowed.")

        # Validate output path
        validate_input_protection([input_file], output_file)
        validate_overwrite(output_file, overwrite=overwrite)

        output_file.parent.mkdir(parents=True, exist_ok=True)

        writer = PdfWriter()

        try:
            for page_number in page_order:
                index = page_number - 1
                page = reader.pages[index]
                writer.add_page(page)

            writer.write(output_file)
        finally:
            writer.close()

    finally:
        reader.close()

    logger.info("Successfully reordered %d PDF pages.", total_pages)
