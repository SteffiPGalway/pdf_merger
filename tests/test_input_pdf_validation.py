from pathlib import Path

import pytest
from pypdf import PdfWriter

from privatepdf import (
    EncryptedPDFError,
    InvalidPDFError,
    extract_pages,
    reorder_pages,
    rotate_pages,
    split_pdf,
)


def execute_operation(
    operation: str,
    input_file: Path,
    output_dir: Path,
) -> None:
    output_file = output_dir / "result.pdf"

    if operation == "split":
        split_pdf(input_file, output_dir)
    elif operation == "extract":
        extract_pages(input_file, output_file, [1])
    elif operation == "rotate":
        rotate_pages(input_file, output_file, 90)
    elif operation == "reorder":
        reorder_pages(input_file, output_file, [1])
    else:
        raise ValueError("Unknown PDF operation.")


@pytest.mark.parametrize(
    "operation",
    ["split", "extract", "rotate", "reorder"],
)
def test_operation_rejects_invalid_pdf(tmp_path, operation):
    # Arrange
    input_file = tmp_path / "invalid.pdf"
    input_file.write_bytes(b"This is not a PDF document.")
    output_dir = tmp_path / "output"

    # Act & Assert
    with pytest.raises(InvalidPDFError):
        execute_operation(operation, input_file, output_dir)

    assert not output_dir.exists()


@pytest.mark.parametrize(
    "operation",
    ["split", "extract", "rotate", "reorder"],
)
def test_operation_rejects_encrypted_pdf(tmp_path, operation):
    # Arrange
    input_file = tmp_path / "encrypted.pdf"
    output_dir = tmp_path / "output"

    writer = PdfWriter()

    try:
        writer.add_blank_page(width=100, height=200)
        writer.encrypt("secret")
        writer.write(input_file)
    finally:
        writer.close()

    # Act & Assert
    with pytest.raises(EncryptedPDFError):
        execute_operation(operation, input_file, output_dir)

    assert not output_dir.exists()
