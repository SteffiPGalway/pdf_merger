import logging
from pathlib import Path

import pytest

from privatepdf.discovery import check_pdfs


def test_check_pdfs_ignores_directories_with_pdf_extension(
    tmp_path: Path,
) -> None:
    """Verify that directories with a PDF extension are ignored."""

    # Arrange
    (tmp_path / "archive.pdf").mkdir()

    # Act
    result = check_pdfs(tmp_path)

    # Assert
    assert result == []


def test_check_pdfs_returns_only_pdf_files(tmp_path: Path) -> None:
    """Verify that only files with a PDF extension are returned."""

    # Arrange
    filenames = [
        "document1.pdf",
        "document2.pdf",
        "image.png",
        "notes.txt",
        "document.pdf.bak",
    ]

    for filename in filenames:
        (tmp_path / filename).touch()

    # Act
    result = check_pdfs(tmp_path)

    # Assert
    assert sorted(result) == [
        tmp_path / "document1.pdf",
        tmp_path / "document2.pdf",
    ]


def test_check_pdfs_is_case_insensitive(tmp_path: Path) -> None:
    """Verify that PDF extensions are matched case-insensitively."""
    # Arrange
    filenames = [
        "document1.PDF",
        "document2.pdf",
        "document3.Pdf",
        "document4.pDf",
    ]

    for filename in filenames:
        (tmp_path / filename).touch()

    # Act
    result = check_pdfs(tmp_path)

    # Assert
    expected_paths = [tmp_path / filename for filename in filenames]

    assert sorted(result) == sorted(expected_paths)


def test_check_pdfs_returns_empty_list_for_empty_directory(
    tmp_path: Path,
) -> None:
    """Verify that an empty directory returns an empty list."""

    # Act
    result = check_pdfs(tmp_path)

    # Assert
    assert result == []


def test_check_pdfs_logs_file_count_without_filenames(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Verify that discovery logs the file count without exposing filenames."""

    # Arrange
    (tmp_path / "confidential.pdf").touch()
    (tmp_path / "private.pdf").touch()

    caplog.set_level(logging.INFO, logger="privatepdf.discovery")

    # Act
    result = check_pdfs(tmp_path)

    # Assert
    assert len(result) == 2
    assert "Found 2 PDF files." in caplog.messages
    assert "confidential.pdf" not in caplog.text
    assert "private.pdf" not in caplog.text
    assert str(tmp_path) not in caplog.text

    assert len(caplog.records) == 1

    record = caplog.records[0]

    assert record.name == "privatepdf.discovery"
    assert record.levelno == logging.INFO


def test_check_pdfs_logs_warning_for_empty_directory(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Verify that discovery logs a warning when no PDFs are found."""

    # Arrange
    caplog.set_level(logging.WARNING, logger="privatepdf.discovery")

    # Act
    result = check_pdfs(tmp_path)

    # Assert
    assert result == []
    assert "No PDF files found in the input directory." in caplog.messages

    # Verify privacy
    assert str(tmp_path) not in caplog.text

    # Verify logger name and log level
    assert len(caplog.records) == 1

    record = caplog.records[0]

    assert record.name == "privatepdf.discovery"
    assert record.levelno == logging.WARNING
