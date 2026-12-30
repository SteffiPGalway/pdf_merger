import logging
from pathlib import Path

import PyPDF2
import pytest
from PyPDF2 import PdfWriter

from privatepdf.merge import merge_pdfs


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
    output_path = tmp_path / "merged.pdf"

    # Act
    merge_pdfs([file2, file1], output_path)

    # Assert
    reader = PyPDF2.PdfReader(output_path)

    expected_page_sizes = [(150, 250), (100, 200)]

    actual_page_sizes = [
        (page.mediabox.width, page.mediabox.height) for page in reader.pages
    ]

    assert actual_page_sizes == expected_page_sizes


@pytest.mark.parametrize("file_count", [0, 1])
def test_merge_pdfs_rejects_insufficient_input_files(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
    file_count: int,
) -> None:
    """Verify that merging fewer than two documents raises a ValueError."""

    # Arrange
    output_file = tmp_path / "merged.pdf"

    # Act and Assert
    with pytest.raises(ValueError):
        merge_pdfs(sample_pdfs[:file_count], output_file)


def test_merge_pdfs_rejects_existing_output_file(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
) -> None:
    """Verify that existing output files are protected by default."""

    # Arrange
    output_file = tmp_path / "merged.pdf"
    output_file.touch()

    # Act and Assert
    with pytest.raises(FileExistsError):
        merge_pdfs(sample_pdfs, output_file)


def test_merge_pdfs_overwrites_existing_output_file(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
) -> None:
    """Verify that an existing output file can be overwritten explicitly."""

    # Arrange
    output_file = tmp_path / "merged.pdf"
    output_file.touch()

    # Act
    merge_pdfs(sample_pdfs, output_file, overwrite=True)

    # Assert
    reader = PyPDF2.PdfReader(output_file)
    assert len(reader.pages) == 2


@pytest.mark.parametrize("overwrite", [False, True])
def test_merge_pdfs_rejects_input_file_as_output(
    sample_pdfs: tuple[Path, Path],
    overwrite: bool,
) -> None:
    """Verify that input files cannot be overwritten."""

    # Arrange
    output_file = sample_pdfs[0]

    # Act and Assert
    with pytest.raises(ValueError):
        merge_pdfs(sample_pdfs, output_file, overwrite=overwrite)


@pytest.mark.parametrize("overwrite", [False, True])
def test_merge_pdfs_rejects_hardlink_as_output(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
    overwrite: bool,
) -> None:
    """Verify that hardlinks to input files cannot be used as output."""

    # Arrange
    file1 = sample_pdfs[0]
    output_file = tmp_path / "merged.pdf"
    output_file.hardlink_to(file1)

    # Act and Assert
    with pytest.raises(ValueError):
        merge_pdfs(sample_pdfs, output_file, overwrite=overwrite)


@pytest.mark.parametrize("overwrite", [False, True])
def test_merge_pdfs_rejects_symlink_as_output(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
    overwrite: bool,
) -> None:
    """Verify that symlinks to input files cannot be used as output."""
    # Arrange
    file1 = sample_pdfs[0]
    output_file = tmp_path / "merged.pdf"
    output_file.symlink_to(file1)

    # Act and Assert
    with pytest.raises(ValueError):
        merge_pdfs(sample_pdfs, output_file, overwrite=overwrite)


@pytest.mark.parametrize("overwrite", [False, True])
def test_merge_pdfs_rejects_alternative_path_as_output(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
    overwrite: bool,
) -> None:
    """Verify that alternative paths to input files cannot be used as output."""
    # Arrange
    file1 = sample_pdfs[0]
    output_file = tmp_path / ".." / tmp_path.name / file1.name

    # Act and Assert
    with pytest.raises(ValueError):
        merge_pdfs(sample_pdfs, output_file, overwrite=overwrite)


def test_merge_pdfs_rejects_missing_input_file(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
) -> None:
    """Verify that missing input files raise a FileNotFoundError."""
    # Arrange
    file1 = sample_pdfs[0]
    missing_file = tmp_path / "missing.pdf"
    output_file = tmp_path / "merged.pdf"

    # Act and Assert
    with pytest.raises(FileNotFoundError):
        merge_pdfs([missing_file, file1], output_file)


def test_merge_pdfs_rejects_missing_input_with_existing_output(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
) -> None:
    """Verify that missing input files raise a FileNotFoundError
    even when overwriting an existing output file is allowed."""
    # Arrange
    file1 = sample_pdfs[0]
    missing_file = tmp_path / "missing.pdf"
    output_file = tmp_path / "merged.pdf"
    output_file.touch()

    # Act and Assert
    with pytest.raises(FileNotFoundError):
        merge_pdfs([missing_file, file1], output_file, overwrite=True)


def test_merge_pdfs_logs_file_count_without_filenames(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Verify that merging logs the file count without exposing filenames."""

    # Arrange
    output_file = tmp_path / "merged.pdf"

    caplog.set_level(logging.INFO, logger="privatepdf.merge")

    # Act
    merge_pdfs(sample_pdfs, output_file)

    # Assert
    assert output_file.exists()
    assert "Successfully merged 2 PDF files." in caplog.messages

    # Verify privacy
    assert "File1.pdf" not in caplog.text
    assert "File2.pdf" not in caplog.text
    assert output_file.name not in caplog.text
    assert str(tmp_path) not in caplog.text

    # Verify logger name and log level
    assert len(caplog.records) == 1

    record = caplog.records[0]

    assert record.name == "privatepdf.merge"
    assert record.levelno == logging.INFO
