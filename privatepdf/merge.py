import logging
from collections.abc import Sequence
from contextlib import ExitStack
from pathlib import Path

from pypdf import PdfReader, PdfWriter

from privatepdf._validation import (
    validate_boolean_type,
    validate_input_file,
    validate_input_protection,
    validate_overwrite,
    validate_path_type,
    validate_pdf_content,
    validate_sequence_type,
)

logger = logging.getLogger(__name__)


def merge_pdfs(
    input_files: Sequence[Path],
    output_file: Path,
    *,
    overwrite: bool = False,
) -> None:
    """Merge PDF documents into a single output file.

    Preserve the input order and allow duplicate documents.

    Args:
        input_files: Ordered sequence of PDF file paths. Files may
            originate from different directories.
        output_file: Destination path for the merged PDF.
        overwrite: Whether to allow overwriting an existing output file.
            Defaults to False.

    Raises:
        TypeError: If any parameter or input sequence element
            has an invalid type.
        ValueError: If fewer than two input documents are provided
            or the output file refers to an input file.
        FileExistsError: If the output file already exists and
            overwriting is not allowed.
        FileNotFoundError: If an input file does not exist.
        IsADirectoryError: If an input path is a directory.
        PermissionError: If the required file access is denied.
        InvalidPDFError: If an input file is not a regular file,
            is empty, or contains an invalid or unprocessable PDF.
        EncryptedPDFError: If an input PDF is encrypted.
    """
    # Phase 0: Validate parameter types
    validate_sequence_type(input_files, "input_files")
    for pdf_path in input_files:
        validate_path_type(pdf_path, "Each element in input_files")

    validate_path_type(output_file, "output_file")
    validate_boolean_type(overwrite, "overwrite")

    # Phase 1: Validate merge requirements
    if len(input_files) < 2:
        raise ValueError("At least two input documents are required.")

    validate_input_protection(input_files, output_file)
    validate_overwrite(output_file, overwrite=overwrite)

    with ExitStack() as stack:
        readers: list[PdfReader] = []

        # Phase 2: Validate all input documents
        for pdf_path in input_files:
            validate_input_file(pdf_path)
            reader = validate_pdf_content(pdf_path)

            stack.callback(reader.close)
            readers.append(reader)

        # Phase 3: Merge validated documents
        writer = PdfWriter()
        stack.callback(writer.close)

        for reader in readers:
            writer.append(reader)

        # Phase 4: Write output document
        output_file.parent.mkdir(parents=True, exist_ok=True)
        writer.write(output_file)

    logger.info("Successfully merged %d PDF files.", len(input_files))
