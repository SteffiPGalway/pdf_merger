import logging
from collections.abc import Sequence
from pathlib import Path

from pypdf import PdfWriter

from privatepdf._validation import (
    validate_boolean_type,
    validate_input_file,
    validate_input_protection,
    validate_integer_type,
    validate_overwrite,
    validate_page_range,
    validate_path_type,
    validate_pdf_content,
    validate_sequence_type,
)

logger = logging.getLogger(__name__)


def extract_pages(
    input_file: Path,
    output_file: Path,
    pages: Sequence[int],
    *,
    overwrite: bool = False,
) -> None:
    """Extract selected pages from a PDF into a new document.

    Use one-based page numbering, preserve the requested page
    order and allow duplicate page selections.

    Args:
        input_file: Path to the source PDF document.
        output_file: Path to the generated PDF document.
        pages: Sequence of one-based page numbers to extract.
        overwrite: Whether to allow overwriting an existing output file.
            Defaults to False.

    Raises:
        TypeError: If any parameter or page sequence element
            has an invalid type.
        ValueError: If the page selection is empty, a page number
            is out of range or the output refers to the input file.
        FileExistsError: If the output file exists and overwriting
            is not allowed.
        FileNotFoundError: If the input file does not exist.
        IsADirectoryError: If the input path is a directory.
        PermissionError: If the required file access is denied.
        InvalidPDFError: If the input file is not a regular file,
            is empty, or contains an invalid or unprocessable PDF.
        EncryptedPDFError: If the input PDF is encrypted.
    """
    # Phase 0: Validate parameter types
    validate_path_type(input_file, "input_file")
    validate_path_type(output_file, "output_file")

    validate_sequence_type(pages, "pages")
    for page_number in pages:
        validate_integer_type(page_number, "Each element in pages")

    validate_boolean_type(overwrite, "overwrite")

    validate_input_file(input_file)
    reader = validate_pdf_content(input_file)

    try:
        total_pages = len(reader.pages)

        # Validate page selection
        if not pages:
            raise ValueError("At least one page must be selected.")

        validate_page_range(pages, total_pages)

        # Validate output path
        validate_input_protection([input_file], output_file)
        validate_overwrite(output_file, overwrite=overwrite)

        output_file.parent.mkdir(parents=True, exist_ok=True)

        writer = PdfWriter()

        try:
            for page_number in pages:
                page = reader.pages[page_number - 1]
                writer.add_page(page)

            writer.write(output_file)
        finally:
            writer.close()

    finally:
        reader.close()

    logger.info("Successfully extracted %d PDF pages.", len(pages))
