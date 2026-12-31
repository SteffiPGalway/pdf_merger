from pathlib import Path

import pytest
from pypdf import PdfWriter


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


@pytest.fixture
def multipage_pdf(tmp_path: Path) -> Path:
    """Create a three-page PDF with different page sizes."""
    file_path = tmp_path / "multipage.pdf"
    writer = PdfWriter()

    try:
        writer.add_blank_page(width=100, height=200)
        writer.add_blank_page(width=150, height=250)
        writer.add_blank_page(width=200, height=300)

        writer.write(file_path)
    finally:
        writer.close()

    return file_path
