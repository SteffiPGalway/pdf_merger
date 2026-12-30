from pathlib import Path

import pytest
from PyPDF2 import PdfReader

from merge_pdf import main


def test_main_merges_two_pdf_files(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that the application merges two PDF files successfully."""

    # Arrange
    monkeypatch.chdir(tmp_path)

    input_dir = tmp_path / "input"
    input_dir.mkdir()

    for pdf_file in sample_pdfs:
        pdf_file.rename(input_dir / pdf_file.name)

    output_file = tmp_path / "output" / "merged.pdf"

    # Act
    main()

    # Assert
    assert output_file.exists()

    reader = PdfReader(output_file)
    assert len(reader.pages) == 2


def test_main_does_not_merge_single_pdf_file(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that the application does not merge a single PDF file."""

    # Arrange
    monkeypatch.chdir(tmp_path)

    input_dir = tmp_path / "input"
    input_dir.mkdir()

    pdf_file = sample_pdfs[0]
    pdf_file.rename(input_dir / pdf_file.name)

    output_file = tmp_path / "output" / "merged.pdf"

    # Act
    main()

    # Assert
    assert not output_file.exists()


def test_main_does_not_merge_without_pdf_files(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that the application does not merge without PDF files."""
    # Arrange
    monkeypatch.chdir(tmp_path)

    input_dir = tmp_path / "input"
    input_dir.mkdir()

    output_file = tmp_path / "output" / "merged.pdf"

    # Act
    main()

    # Assert
    assert not output_file.exists()
