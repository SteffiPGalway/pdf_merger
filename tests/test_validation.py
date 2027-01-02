import os
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from pypdf import PdfReader, PdfWriter

from privatepdf._validation import (
    validate_boolean_type,
    validate_input_file,
    validate_input_protection,
    validate_integer_type,
    validate_overwrite,
    validate_page_range,
    validate_path_type,
    validate_pdf_content,
    validate_sequence_type,
)
from privatepdf.exceptions import EncryptedPDFError, InvalidPDFError


def mock_pdf_reader(input_file):
    raise PermissionError("Permission denied.")


def test_validate_input_protection_rejects_identical_path(tmp_path):
    # Arrange
    output_file = tmp_path / "document.pdf"
    output_file.touch()

    # Act & Assert
    with pytest.raises(
        ValueError,
        match=r"^Output file must not be an input file\.$",
    ):
        validate_input_protection([output_file], output_file)


def test_validate_input_protection_accepts_nonexistent_output(tmp_path):
    # Arrange
    input_file = tmp_path / "input.pdf"
    input_file.touch()

    output_file = tmp_path / "output.pdf"

    # Act & Assert
    result = validate_input_protection([input_file], output_file)

    assert result is None
    assert not output_file.exists()


def test_validate_input_protection_accepts_different_existing_output(tmp_path):
    # Arrange
    input_file = tmp_path / "input.pdf"
    input_file.touch()

    output_file = tmp_path / "output.pdf"
    output_file.touch()

    # Act & Assert
    result = validate_input_protection([input_file], output_file)

    assert result is None
    assert input_file.exists()
    assert output_file.exists()


def test_validate_input_protection_rejects_symlink(tmp_path):
    # Arrange
    input_file = tmp_path / "input.pdf"
    input_file.touch()

    output_file = tmp_path / "output.pdf"
    output_file.symlink_to(input_file)

    # Act & Assert
    with pytest.raises(
        ValueError,
        match=r"^Output file must not be an input file\.$",
    ):
        validate_input_protection([input_file], output_file)


def test_validate_input_protection_rejects_hardlink(tmp_path):
    # Arrange
    input_file = tmp_path / "input.pdf"
    input_file.touch()

    output_file = tmp_path / "output.pdf"
    output_file.hardlink_to(input_file)

    # Act & Assert
    with pytest.raises(
        ValueError,
        match=r"^Output file must not be an input file\.$",
    ):
        validate_input_protection([input_file], output_file)


def test_validate_input_protection_rejects_alternative_path(tmp_path):
    # Arrange
    input_file = tmp_path / "input.pdf"
    input_file.touch()

    subdir = tmp_path / "subdir"
    subdir.mkdir()

    output_file = subdir / ".." / "input.pdf"

    # Act & Assert
    with pytest.raises(
        ValueError,
        match=r"^Output file must not be an input file\.$",
    ):
        validate_input_protection([input_file], output_file)


def test_validate_input_protection_rejects_second_input_file(tmp_path):
    # Arrange
    input_file1 = tmp_path / "input1.pdf"
    input_file1.touch()

    input_file2 = tmp_path / "input2.pdf"
    input_file2.touch()

    output_file = tmp_path / "output.pdf"

    output_file.hardlink_to(input_file2)

    # Act & Assert
    with pytest.raises(
        ValueError,
        match=r"^Output file must not be an input file\.$",
    ):
        validate_input_protection(
            [input_file1, input_file2],
            output_file,
        )


def test_validate_overwrite_rejects_existing_output_by_default(tmp_path):
    # Arrange
    output_file = tmp_path / "output.pdf"
    output_file.touch()

    # Act & Assert
    with pytest.raises(
        FileExistsError,
        match=r"^Output file already exists\.$",
    ):
        validate_overwrite(output_file)


def test_validate_overwrite_accepts_existing_output_when_enabled(tmp_path):
    # Arrange
    output_file = tmp_path / "output.pdf"
    output_file.touch()

    # Act
    result = validate_overwrite(output_file, overwrite=True)

    # Assert
    assert result is None
    assert output_file.exists()


@pytest.mark.parametrize("overwrite", [False, True])
def test_validate_overwrite_accepts_nonexistent_output(tmp_path, overwrite):
    # Arrange
    output_file = tmp_path / "output.pdf"

    # Act
    result = validate_overwrite(output_file, overwrite=overwrite)

    # Assert
    assert result is None
    assert not output_file.exists()


@pytest.mark.parametrize(
    "pages",
    [
        [1, 3, 5],
        [3, 1, 3],
        [],
    ],
)
def test_validate_page_range_accepts_valid_pages(pages):
    total_pages = 5
    result = validate_page_range(pages, total_pages)

    assert result is None


@pytest.mark.parametrize(
    "pages",
    [
        [0, 2],
        [-1, 2],
        [1, 6],
    ],
)
def test_validate_page_range_rejects_invalid_pages(pages):
    total_pages = 5

    with pytest.raises(
        ValueError,
        match=r"^Page number out of range\.$",
    ):
        validate_page_range(pages, total_pages)


def test_validate_input_file_accepts_regular_file(tmp_path):
    # Arrange
    input_file = tmp_path / "input.pdf"
    input_file.write_bytes(b"Sample content")

    # Act & Assert
    result = validate_input_file(input_file)

    assert result is None


def test_validate_input_file_rejects_missing_file(tmp_path):
    # Arrange
    input_file = tmp_path / "missing.pdf"

    # Act & Assert
    with pytest.raises(FileNotFoundError):
        validate_input_file(input_file)


def test_validate_input_file_rejects_directory(tmp_path):
    # Arrange
    input_dir = tmp_path / "input_directory"
    input_dir.mkdir()

    # Act & Assert
    with pytest.raises(
        IsADirectoryError,
        match=r"^Input path is a directory\.$",
    ):
        validate_input_file(input_dir)


def test_validate_input_file_rejects_empty_file(tmp_path):
    # Arrange
    empty_file = tmp_path / "empty_file.pdf"
    empty_file.touch()

    # Act & Assert
    with pytest.raises(
        InvalidPDFError,
        match=r"^Input file is empty\.$",
    ):
        validate_input_file(empty_file)


@pytest.mark.skipif(
    not hasattr(os, "mkfifo"),
    reason="Named pipes are not supported on this platform.",
)
def test_validate_input_file_rejects_named_pipe(tmp_path):
    # Arrange
    input_pipe = tmp_path / "input.pipe"
    os.mkfifo(input_pipe)

    # Act & Assert
    with pytest.raises(
        InvalidPDFError,
        match=r"^Input path is not a regular file\.$",
    ):
        validate_input_file(input_pipe)


def test_validate_input_file_accepts_symlink(tmp_path):
    # Arrange
    input_file = tmp_path / "input.pdf"
    input_file.write_bytes(b"Sample content")

    link_file = tmp_path / "link.pdf"
    link_file.symlink_to(input_file)

    # Act
    result = validate_input_file(link_file)

    # Assert
    assert result is None


def test_validate_pdf_content_accepts_valid_pdf(multipage_pdf):
    # Arrange
    reader = validate_pdf_content(multipage_pdf)

    # Act & Assert
    try:
        assert isinstance(reader, PdfReader)
        assert len(reader.pages) == 3
    finally:
        reader.close()


def test_validate_pdf_content_rejects_non_pdf_file(tmp_path):
    # Arrange
    invalid_file = tmp_path / "invalid.pdf"
    invalid_file.write_bytes(b"This is not a PDF document.")

    # Act & Assert
    with pytest.raises(
        InvalidPDFError,
        match=r"^Input file is not a valid or processable PDF\.$",
    ):
        validate_pdf_content(invalid_file)


def test_validate_pdf_content_rejects_corrupted_pdf(tmp_path):
    # Arrange
    corrupted_file = tmp_path / "corrupted.pdf"
    corrupted_file.write_bytes(b"%PDF-1.7\n1 0 obj\n")

    # Act & Assert
    with pytest.raises(
        InvalidPDFError,
        match=r"^Input file is not a valid or processable PDF\.$",
    ):
        validate_pdf_content(corrupted_file)


def test_validate_pdf_content_rejects_pdf_without_pages(tmp_path):
    # Arrange
    no_pages_file = tmp_path / "no_pages.pdf"
    writer = PdfWriter()

    try:
        writer.write(no_pages_file)
    finally:
        writer.close()

    # Act & Assert
    with pytest.raises(
        InvalidPDFError,
        match=r"^PDF document contains no pages\.$",
    ):
        validate_pdf_content(no_pages_file)


@pytest.mark.parametrize("password", ["secret", ""])
def test_validate_pdf_content_rejects_encrypted_pdf(tmp_path, password):
    # Arrange
    encrypted_file = tmp_path / "encrypted.pdf"
    writer = PdfWriter()

    try:
        writer.add_blank_page(width=100, height=200)
        writer.encrypt(password)
        writer.write(encrypted_file)
    finally:
        writer.close()

    # Act & Assert
    with pytest.raises(
        EncryptedPDFError,
        match=r"^Encrypted PDF documents are not supported\.$",
    ):
        validate_pdf_content(encrypted_file)


def test_validate_pdf_content_propagates_permission_error(multipage_pdf, monkeypatch):
    # Arrange
    monkeypatch.setattr(
        "privatepdf._validation.PdfReader",
        mock_pdf_reader,
    )

    # Act & Assert
    with pytest.raises(
        PermissionError,
        match=r"^Permission denied\.$",
    ):
        validate_pdf_content(multipage_pdf)


def test_validate_pdf_content_closes_reader_on_validation_failure(
    multipage_pdf, monkeypatch
):
    # Arrange
    mock_reader = MagicMock(spec=PdfReader)
    mock_reader.is_encrypted = True

    monkeypatch.setattr(
        "privatepdf._validation.PdfReader",
        lambda input_file: mock_reader,
    )

    # Act & Assert
    with pytest.raises(
        EncryptedPDFError,
        match=r"^Encrypted PDF documents are not supported\.$",
    ):
        validate_pdf_content(multipage_pdf)

    # Assert
    mock_reader.close.assert_called_once_with()


def test_validate_pdf_content_keeps_reader_open_on_success(multipage_pdf, monkeypatch):
    # Arrange
    mock_reader = MagicMock(spec=PdfReader)
    mock_reader.is_encrypted = False
    mock_reader.pages = [MagicMock(), MagicMock(), MagicMock()]

    monkeypatch.setattr(
        "privatepdf._validation.PdfReader",
        lambda input_file: mock_reader,
    )

    # Act
    reader = validate_pdf_content(multipage_pdf)

    # Assert
    assert reader is mock_reader
    mock_reader.close.assert_not_called()


def test_validate_path_type_accepts_path():
    validate_path_type(Path("document.pdf"), "input_file")


@pytest.mark.parametrize(
    "value",
    [
        "document.pdf",
        None,
        123,
        3.14,
        True,
        ["document.pdf"],
    ],
)
def test_validate_path_type_rejects_invalid_types(value):
    with pytest.raises(
        TypeError,
        match=r"^input_file must be a Path object\.$",
    ):
        validate_path_type(value, "input_file")


@pytest.mark.parametrize(
    "value",
    [
        [1, 2, 3],
        (1, 2, 3),
        range(1, 4),
        [],
        (),
        [Path("document.pdf")],
        ["Hello", "World"],
    ],
)
def test_validate_sequence_type_accepts_sequences(value):
    validate_sequence_type(value, "pages")


@pytest.mark.parametrize(
    "value",
    [
        123,
        3.14,
        True,
        None,
        {1, 2, 3},
        {"page": 1},
    ],
)
def test_validate_sequence_type_rejects_non_sequences(value):
    with pytest.raises(
        TypeError,
        match=r"^pages must be a sequence\.$",
    ):
        validate_sequence_type(value, "pages")


@pytest.mark.parametrize(
    "value",
    [
        "123",
        b"123",
        "",
        b"",
    ],
)
def test_validate_sequence_type_rejects_strings_and_bytes(value):
    with pytest.raises(
        TypeError,
        match=r"^pages must not be a string or bytes\.$",
    ):
        validate_sequence_type(value, "pages")


@pytest.mark.parametrize(
    "value",
    [1, 90, 180, 270, 0, -5],
)
def test_validate_integer_type_accepts_integers(value):
    validate_integer_type(value, "rotation")


@pytest.mark.parametrize(
    "value",
    [
        90.0,
        3.14,
        "90",
        None,
        [90],
        (90,),
    ],
)
def test_validate_integer_type_rejects_non_integers(value):
    with pytest.raises(
        TypeError,
        match=r"^rotation must be an integer\.$",
    ):
        validate_integer_type(value, "rotation")


@pytest.mark.parametrize("value", [True, False])
def test_validate_integer_type_rejects_booleans(value):
    with pytest.raises(
        TypeError,
        match=r"^rotation must not be a bool\.$",
    ):
        validate_integer_type(value, "rotation")


@pytest.mark.parametrize("value", [True, False])
def test_validate_boolean_type_accepts_booleans(value):
    validate_boolean_type(value, "overwrite")


@pytest.mark.parametrize(
    "value",
    [
        0,
        1,
        1.0,
        "True",
        "False",
        None,
        [],
    ],
)
def test_validate_boolean_type_rejects_non_booleans(value):
    with pytest.raises(
        TypeError,
        match=r"^overwrite must be a bool\.$",
    ):
        validate_boolean_type(value, "overwrite")
