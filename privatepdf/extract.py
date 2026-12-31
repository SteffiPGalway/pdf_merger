import logging
from collections.abc import Sequence
from pathlib import Path

from pypdf import PdfReader, PdfWriter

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
        overwrite: Whether to overwrite an existing output file.

    Raises:
        ValueError: If the page selection is empty, a page number
            is out of range or the output refers to the input file.
        FileExistsError: If the output file exists and overwriting
            is not allowed.
        FileNotFoundError: If the input file does not exist.
    """
    reader = PdfReader(input_file)
    total_pages = len(reader.pages)

    # Validate page selection
    if not pages:
        raise ValueError("At least one page must be selected.")

    for page_number in pages:
        if page_number < 1 or page_number > total_pages:
            raise ValueError("Page number out of range.")

    # Validate output path
    if output_file == input_file:
        raise ValueError("Output file must not be an input file.")

    if output_file.exists():
        if output_file.samefile(input_file):
            raise ValueError("Output file must not be an input file.")

        if not overwrite:
            raise FileExistsError("Output file already exists.")

    output_file.parent.mkdir(parents=True, exist_ok=True)

    writer = PdfWriter()

    try:
        for page_number in pages:
            page = reader.pages[page_number - 1]
            writer.add_page(page)

        writer.write(output_file)
    finally:
        writer.close()

    logger.info("Successfully extracted %d PDF pages.", len(pages))
