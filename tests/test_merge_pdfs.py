import logging
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from pypdf import PdfReader, PdfWriter

from privatepdf.exceptions import EncryptedPDFError, InvalidPDFError
from privatepdf.merge import merge_pdfs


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
    reader = PdfReader(output_path)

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
    reader = PdfReader(output_file)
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


def test_merge_pdfs_allows_duplicate_input_files(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
) -> None:
    """Verify that duplicate input documents are allowed."""

    # Arrange
    file1, file2 = sample_pdfs
    output_path = tmp_path / "duplicate.pdf"

    # Act
    merge_pdfs([file1, file2, file1], output_path)

    # Assert
    reader = PdfReader(output_path)

    expected_page_sizes = [
        (100, 200),
        (150, 250),
        (100, 200),
    ]

    actual_page_sizes = [
        (page.mediabox.width, page.mediabox.height) for page in reader.pages
    ]

    assert actual_page_sizes == expected_page_sizes


def test_merge_pdfs_from_different_directories(
    sample_pdfs: tuple[Path, Path],
    tmp_path: Path,
) -> None:
    """Verify that PDFs from different directories can be merged."""

    # Arrange
    file1, file2 = sample_pdfs

    invoice_dir = tmp_path / "invoices"
    invoice_dir.mkdir()

    booking_dir = tmp_path / "bookings"
    booking_dir.mkdir()

    file1 = file1.rename(invoice_dir / file1.name)
    file2 = file2.rename(booking_dir / file2.name)

    output_file = tmp_path / "merged.pdf"

    # Act
    merge_pdfs([file1, file2], output_file)

    # Assert
    reader = PdfReader(output_file)

    expected_page_sizes = [
        (100, 200),
        (150, 250),
    ]

    actual_page_sizes = [
        (page.mediabox.width, page.mediabox.height) for page in reader.pages
    ]

    assert actual_page_sizes == expected_page_sizes


def test_merge_pdfs_rejects_invalid_input_document(sample_pdfs, tmp_path):
    # Arrange
    file1, file2 = sample_pdfs

    invalid_file = tmp_path / "invalid.pdf"
    invalid_file.write_bytes(b"This is not a PDF document.")

    output_file = tmp_path / "merged.pdf"

    # Act & Assert
    with pytest.raises(InvalidPDFError):
        merge_pdfs([file1, invalid_file, file2], output_file)

    # Assert
    assert not output_file.exists()


def test_merge_pdfs_preserves_output_on_encrypted_input(sample_pdfs, tmp_path):
    # Arrange
    file1, file2 = sample_pdfs
    encrypted_file = tmp_path / "encrypted.pdf"

    writer = PdfWriter()
    try:
        writer.add_blank_page(width=100, height=200)
        writer.encrypt("secret")
        writer.write(encrypted_file)
    finally:
        writer.close()

    output_file = tmp_path / "merged.pdf"
    merge_pdfs([file1, file2], output_file)
    original_content = output_file.read_bytes()

    # Act & Assert
    with pytest.raises(EncryptedPDFError):
        merge_pdfs(
            [file1, encrypted_file, file2],
            output_file,
            overwrite=True,
        )

    # Assert
    assert output_file.read_bytes() == original_content


def test_merge_pdfs_closes_readers_on_validation_failure(
    sample_pdfs, tmp_path, monkeypatch
):
    # Arrange
    file1, file2 = sample_pdfs
    output_file = tmp_path / "merged.pdf"

    mock_reader = MagicMock(spec=PdfReader)

    mock_validate = MagicMock(
        side_effect=[
            mock_reader,
            InvalidPDFError("Invalid PDF document."),
        ]
    )

    monkeypatch.setattr(
        "privatepdf.merge.validate_pdf_content",
        mock_validate,
    )

    # Act & Assert
    with pytest.raises(InvalidPDFError):
        merge_pdfs([file1, file2], output_file)

    # Assert
    mock_reader.close.assert_called_once_with()
    assert not output_file.exists()
