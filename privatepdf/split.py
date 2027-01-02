import logging
from pathlib import Path

from pypdf import PdfWriter

from privatepdf._validation import (
    validate_boolean_type,
    validate_input_file,
    validate_input_protection,
    validate_overwrite,
    validate_path_type,
    validate_pdf_content,
)

logger = logging.getLogger(__name__)


def split_pdf(
    input_file: Path,
    output_dir: Path,
    *,
    overwrite: bool = False,
) -> list[Path]:
    """Split a PDF document into individual single-page PDF files.

    Preserve the original page order and use one-based page numbering
    in the generated filenames.

    Args:
        input_file: Path to the PDF document to split.
        output_dir: Destination directory for the generated PDF files.
        overwrite: Whether to allow overwriting existing output files.
            Defaults to False.

    Returns:
        List of generated PDF file paths in their original page order.

    Raises:
        TypeError: If any parameter has an invalid type.
        ValueError: If an output file refers to the input file.
        FileExistsError: If an output file already exists and
            overwriting is not allowed.
        FileNotFoundError: If the input file does not exist.
        IsADirectoryError: If the input path is a directory.
        PermissionError: If the required file access is denied.
        InvalidPDFError: If the input file is not a regular file,
            is empty, or contains an invalid or unprocessable PDF.
        EncryptedPDFError: If the input PDF is encrypted.
    """
    # Phase 0: Validate parameter types
    validate_path_type(input_file, "input_file")
    validate_path_type(output_dir, "output_dir")
    validate_boolean_type(overwrite, "overwrite")

    validate_input_file(input_file)
    reader = validate_pdf_content(input_file)

    try:
        planned_output_files: list[Path] = []
        output_files: list[Path] = []

        # Phase 1: Prepare and validate output paths
        for page_number in range(1, len(reader.pages) + 1):
            output_file = output_dir / f"{input_file.stem}_page_{page_number}.pdf"

            validate_input_protection([input_file], output_file)
            validate_overwrite(output_file, overwrite=overwrite)

            planned_output_files.append(output_file)

        output_dir.mkdir(parents=True, exist_ok=True)

        # Phase 2: Split PDF
        for page, output_file in zip(reader.pages, planned_output_files):
            writer = PdfWriter()

            try:
                writer.add_page(page)
                writer.write(output_file)
            finally:
                writer.close()

            output_files.append(output_file)

    finally:
        reader.close()

    logger.info(
        "Successfully split PDF into %d files.",
        len(output_files),
    )

    return output_files
