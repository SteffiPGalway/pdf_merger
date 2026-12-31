import logging
from pathlib import Path

import pytest
from pypdf import PdfReader

from privatepdf.extract import extract_pages


def test_extract_pages(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "extracted.pdf"
    pages = [3, 1]

    extract_pages(multipage_pdf, output_file, pages)

    reader = PdfReader(output_file)

    assert len(reader.pages) == 2

    expected_sizes = [
        (200, 300),
        (100, 200),
    ]

    for page, expected_size in zip(reader.pages, expected_sizes):
        actual_size = (page.mediabox.width, page.mediabox.height)
        assert actual_size == expected_size


def test_extract_pages_allows_duplicates(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "extracted_duplicates.pdf"
    pages = [2, 1, 2]

    extract_pages(multipage_pdf, output_file, pages)

    reader = PdfReader(output_file)

    assert len(reader.pages) == 3

    expected_sizes = [
        (150, 250),
        (100, 200),
        (150, 250),
    ]

    for page, expected_size in zip(reader.pages, expected_sizes):
        actual_size = (page.mediabox.width, page.mediabox.height)
        assert actual_size == expected_size


def test_extract_pages_empty_selection(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "extracted_empty.pdf"
    pages = []

    with pytest.raises(ValueError):
        extract_pages(multipage_pdf, output_file, pages)

    assert not output_file.exists()


@pytest.mark.parametrize("pages", [[0], [-1], [4]])
def test_extract_pages_invalid_page_numbers(
    multipage_pdf: Path,
    tmp_path: Path,
    pages: list[int],
) -> None:
    output_file = tmp_path / "extracted_invalid.pdf"

    with pytest.raises(ValueError):
        extract_pages(multipage_pdf, output_file, pages)

    assert not output_file.exists()


def test_extract_pages_prevents_overwrite(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "extracted.pdf"
    pages = [1, 2]

    extract_pages(multipage_pdf, output_file, pages)

    original_content = output_file.read_bytes()

    with pytest.raises(FileExistsError):
        extract_pages(multipage_pdf, output_file, pages)

    assert output_file.read_bytes() == original_content


def test_extract_pages_allows_overwrite(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "extracted.pdf"
    pages = [1, 2]

    extract_pages(multipage_pdf, output_file, pages)

    pages = [3]

    extract_pages(multipage_pdf, output_file, pages, overwrite=True)

    reader = PdfReader(output_file)

    assert len(reader.pages) == 1

    page = reader.pages[0]

    actual_size = (page.mediabox.width, page.mediabox.height)

    assert actual_size == (200, 300)


def test_extract_pages_protects_input_file(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    original_content = multipage_pdf.read_bytes()
    output_file = tmp_path / "linked.pdf"

    output_file.symlink_to(multipage_pdf)

    pages = [1]

    with pytest.raises(ValueError):
        extract_pages(multipage_pdf, output_file, pages, overwrite=True)

    assert multipage_pdf.read_bytes() == original_content


def test_extract_pages_missing_input(
    tmp_path: Path,
) -> None:
    input_file = tmp_path / "missing.pdf"

    output_file = tmp_path / "extracted.pdf"

    pages = [1]

    with pytest.raises(FileNotFoundError):
        extract_pages(input_file, output_file, pages)

    assert not output_file.exists()


def test_extract_pages_privacy_logging(
    multipage_pdf: Path,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    output_file = tmp_path / "extracted.pdf"
    pages = [1, 3]

    with caplog.at_level(logging.INFO):
        extract_pages(multipage_pdf, output_file, pages)

    assert "Successfully extracted 2 PDF pages." in caplog.text

    assert multipage_pdf.name not in caplog.text

    assert str(multipage_pdf) not in caplog.text
    assert output_file.name not in caplog.text
    assert str(output_file) not in caplog.text
