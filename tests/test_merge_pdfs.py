from pathlib import Path

import PyPDF2
import pytest
from PyPDF2 import PdfWriter
from merge_pdf import merge_pdfs


def create_pdf(file_path: Path, width: int, height: int) -> None:
    """Create a single-page PDF with the specified dimensions."""
    writer = PdfWriter()
    writer.add_blank_page(width=width, height=height)

    with open(file_path, "wb") as file:
        writer.write(file)


@pytest.fixture
def sample_pdfs(tmp_path: Path) -> tuple[Path, Path]:
    """Create two synthetic PDF files with different page sizes."""
    file1 = tmp_path / "File1.pdf"
    create_pdf(file1, 100, 200)

    file2 = tmp_path / "File2.pdf"
    create_pdf(file2, 150, 250)

    return file1, file2


def test_merge_pdfs_preserves_page_order(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
) -> None:
    """Verify that merged PDF pages preserve the specified input order."""

    # Arrange
    file1, file2 = sample_pdfs

    # Act
    merge_pdfs([file2.name, file1.name], tmp_path, tmp_path, "merged.pdf")

     # Assert
    output_path = tmp_path / "merged.pdf"
    reader = PyPDF2.PdfReader(output_path)

    expected_page_sizes = [(150, 250), (100, 200)]

    actual_page_sizes = [
        (page.mediabox.width, page.mediabox.height)
        for page in reader.pages
    ]
    assert actual_page_sizes == expected_page_sizes