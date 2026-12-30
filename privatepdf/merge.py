import logging
from collections.abc import Sequence
from pathlib import Path

from PyPDF2 import PdfMerger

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
        ValueError: If fewer than two input documents are provided
            or the output file refers to an input file.
        FileExistsError: If the output file already exists and
            overwriting is not allowed.
        FileNotFoundError: If an input file does not exist.
    """
    if len(input_files) < 2:
        raise ValueError("At least two input documents are required.")

    if output_file in input_files:
        raise ValueError("Output file must not be an input file.")

    if output_file.exists():
        for pdf_path in input_files:
            if output_file.samefile(pdf_path):
                raise ValueError("Output file must not be an input file.")

        if not overwrite:
            raise FileExistsError("Output file already exists.")

    merger = PdfMerger()

    try:
        for pdf_path in input_files:
            merger.append(pdf_path)

        output_file.parent.mkdir(parents=True, exist_ok=True)
        merger.write(output_file)

        logger.info("Successfully merged %d PDF files.", len(input_files))

    finally:
        merger.close()
