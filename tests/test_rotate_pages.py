import logging
from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter

from privatepdf.rotate import rotate_pages


def test_rotate_selected_pages(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "rotated.pdf"

    pages = [2]

    rotate_pages(multipage_pdf, output_file, 90, pages=pages)

    reader = PdfReader(output_file)

    assert len(reader.pages) == 3
    assert reader.pages[0].rotation == 0
    assert reader.pages[1].rotation == 90
    assert reader.pages[2].rotation == 0


def test_rotate_all_pages(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "rotated.pdf"

    rotate_pages(multipage_pdf, output_file, 180)

    reader = PdfReader(output_file)

    assert len(reader.pages) == 3
    assert reader.pages[0].rotation == 180
    assert reader.pages[1].rotation == 180
    assert reader.pages[2].rotation == 180


def test_rotate_relative_to_existing_rotation(
    tmp_path: Path,
) -> None:
    input_file = tmp_path / "already_rotated.pdf"
    output_file = tmp_path / "rotated.pdf"

    # Prepare input document
    writer = PdfWriter()

    try:
        page = writer.add_blank_page(width=100, height=200)
        page.rotate(90)
        writer.write(input_file)
    finally:
        writer.close()

    # Execute rotation
    rotate_pages(input_file, output_file, 90)

    # Verify result
    reader = PdfReader(output_file)

    assert len(reader.pages) == 1
    assert reader.pages[0].rotation == 180


def test_rotate_duplicate_selection(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "rotated.pdf"

    pages = [2, 2]

    rotate_pages(multipage_pdf, output_file, 90, pages=pages)

    reader = PdfReader(output_file)

    assert len(reader.pages) == 3
    assert reader.pages[0].rotation == 0
    assert reader.pages[1].rotation == 90
    assert reader.pages[2].rotation == 0


@pytest.mark.parametrize("rotation", [0, 45, -90, 360])
def test_rotate_invalid_angle(
    multipage_pdf: Path,
    tmp_path: Path,
    rotation: int,
) -> None:
    output_file = tmp_path / "rotated_invalid.pdf"

    with pytest.raises(ValueError):
        rotate_pages(multipage_pdf, output_file, rotation)

    assert not output_file.exists()


def test_rotate_empty_selection(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "rotated_empty.pdf"

    with pytest.raises(ValueError):
        rotate_pages(multipage_pdf, output_file, 90, pages=[])

    assert not output_file.exists()


@pytest.mark.parametrize("pages", [[0], [-1], [4]])
def test_rotate_invalid_page_numbers(
    multipage_pdf: Path,
    tmp_path: Path,
    pages: list[int],
) -> None:
    output_file = tmp_path / "rotated_invalid.pdf"

    with pytest.raises(ValueError):
        rotate_pages(multipage_pdf, output_file, 90, pages=pages)

    assert not output_file.exists()


def test_rotate_prevents_overwrite(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "rotated.pdf"

    rotate_pages(multipage_pdf, output_file, 90)

    original_content = output_file.read_bytes()

    with pytest.raises(FileExistsError):
        rotate_pages(multipage_pdf, output_file, 180)

    assert output_file.read_bytes() == original_content


def test_rotate_allows_overwrite(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "rotated.pdf"

    rotate_pages(multipage_pdf, output_file, 90)

    rotate_pages(
        multipage_pdf,
        output_file,
        270,
        overwrite=True,
    )

    reader = PdfReader(output_file)

    assert len(reader.pages) == 3
    assert reader.pages[0].rotation == 270
    assert reader.pages[1].rotation == 270
    assert reader.pages[2].rotation == 270


def test_rotate_protects_input_file(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    original_content = multipage_pdf.read_bytes()

    output_file = tmp_path / "linked.pdf"
    output_file.symlink_to(multipage_pdf)

    with pytest.raises(ValueError):
        rotate_pages(
            multipage_pdf,
            output_file,
            90,
            overwrite=True,
        )

    assert multipage_pdf.read_bytes() == original_content


def test_rotate_missing_input(
    tmp_path: Path,
) -> None:
    input_file = tmp_path / "missing.pdf"
    output_file = tmp_path / "rotated.pdf"

    with pytest.raises(FileNotFoundError):
        rotate_pages(input_file, output_file, 90)

    assert not output_file.exists()


def test_rotate_privacy_logging(
    multipage_pdf: Path,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    output_file = tmp_path / "rotated.pdf"
    pages = [2, 2, 3]

    with caplog.at_level(logging.INFO):
        rotate_pages(
            multipage_pdf,
            output_file,
            90,
            pages=pages,
        )

    assert "Successfully rotated 2 PDF pages by 90 degrees." in caplog.text

    assert multipage_pdf.name not in caplog.text
    assert str(multipage_pdf) not in caplog.text
    assert output_file.name not in caplog.text
    assert str(output_file) not in caplog.text


def test_rotate_pages_preserves_page_order(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    """Verify that rotation preserves the original page order."""

    # Arrange
    output_path = tmp_path / "rotated.pdf"

    # Act
    rotate_pages(multipage_pdf, output_path, 90, pages=[2])

    # Assert
    reader = PdfReader(output_path)

    expected_page_sizes = [
        (100, 200),
        (150, 250),
        (200, 300),
    ]

    actual_page_sizes = [
        (page.mediabox.width, page.mediabox.height) for page in reader.pages
    ]

    assert actual_page_sizes == expected_page_sizes
