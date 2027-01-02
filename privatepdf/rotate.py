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


def rotate_pages(
    input_file: Path,
    output_file: Path,
    rotation: int,
    *,
    pages: Sequence[int] | None = None,
    overwrite: bool = False,
) -> None:
    """Rotate selected pages of a PDF document.

    Rotate pages clockwise relative to their existing orientation.
    Use one-based page numbering and preserve the original page
    count and order. Duplicate page selections are rotated only once.

    Args:
        input_file: Path to the source PDF document.
        output_file: Path to the generated PDF document.
        rotation: Clockwise rotation angle (90, 180 or 270 degrees).
        pages: Sequence of one-based page numbers to rotate.
            If None, rotate all pages.
        overwrite: Whether to allow overwriting an existing output file.
            Defaults to False.

    Raises:
        TypeError: If any parameter or page sequence element
            has an invalid type.
        ValueError: If the rotation angle is invalid, the page
            selection is empty, a page number is out of range
            or the output refers to the input file.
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
    validate_integer_type(rotation, "rotation")

    if pages is not None:
        validate_sequence_type(pages, "pages")

        for page_number in pages:
            validate_integer_type(page_number, "Each element in pages")

    validate_boolean_type(overwrite, "overwrite")

    validate_input_file(input_file)
    reader = validate_pdf_content(input_file)

    try:
        total_pages = len(reader.pages)

        # Validate rotation angle
        if rotation not in (90, 180, 270):
            raise ValueError("Rotation must be 90, 180 or 270 degrees.")

        # Determine and validate page selection
        if pages is None:
            pages = range(1, total_pages + 1)

        if not pages:
            raise ValueError("At least one page must be selected.")

        validate_page_range(pages, total_pages)

        # Validate output path
        validate_input_protection([input_file], output_file)
        validate_overwrite(output_file, overwrite=overwrite)

        output_file.parent.mkdir(parents=True, exist_ok=True)

        writer = PdfWriter()
        rotated_pages = 0

        try:
            for page_number, page in enumerate(reader.pages, start=1):
                if page_number in pages:
                    page.rotate(rotation)
                    rotated_pages += 1

                writer.add_page(page)

            writer.write(output_file)
        finally:
            writer.close()

    finally:
        reader.close()

    logger.info(
        "Successfully rotated %d PDF pages by %d degrees.",
        rotated_pages,
        rotation,
    )
