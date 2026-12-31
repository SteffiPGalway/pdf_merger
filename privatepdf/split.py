import logging
from pathlib import Path

from pypdf import PdfReader, PdfWriter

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
        ValueError: If an output file refers to the input file.
        FileExistsError: If an output file already exists and
            overwriting is not allowed.
        FileNotFoundError: If the input file does not exist.
    """
    reader = PdfReader(input_file)
    planned_output_files: list[Path] = []
    output_files: list[Path] = []

    # Phase 1: Prepare and validate output paths
    for page_number in range(1, len(reader.pages) + 1):
        # Generate output path
        output_file = output_dir / f"{input_file.stem}_page_{page_number}.pdf"

        # Validate output path
        if output_file == input_file:
            raise ValueError("Output file must not be an input file.")

        if output_file.exists():
            if output_file.samefile(input_file):
                raise ValueError("Output file must not be an input file.")

            if not overwrite:
                raise FileExistsError("Output file already exists.")

        # Collect planned output path
        planned_output_files.append(output_file)

    # Create output directory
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

    logger.info(
        "Successfully split PDF into %d files.",
        len(output_files),
    )

    return output_files
