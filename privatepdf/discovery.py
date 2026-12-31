import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def check_pdfs(input_dir: Path) -> list[Path]:
    """
    Return PDF file paths from the specified directory.

    File extensions are matched case-insensitively.
    Subdirectories are excluded, and original filenames are preserved.

    Args:
        input_dir: Directory to search for PDF files.

    Returns:
         A list of PDF file paths, or an empty list if none are found.
    """

    pdf_files = []
    for file_path in input_dir.iterdir():
        if file_path.suffix.lower() == ".pdf" and file_path.is_file():
            pdf_files.append(file_path)
    if not pdf_files:
        logger.warning("No PDF files found in the input directory.")
    else:
        logger.info("Found %d PDF files.", len(pdf_files))
    return pdf_files
