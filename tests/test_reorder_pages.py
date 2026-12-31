import logging
from pathlib import Path

import pytest
from pypdf import PdfReader

from privatepdf.reorder import reorder_pages


def test_reorder_pages(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "reordered.pdf"
    pages = [3, 1, 2]

    reorder_pages(multipage_pdf, output_file, pages)

    reader = PdfReader(output_file)

    assert len(reader.pages) == 3

    expected_sizes = [
        (200, 300),
        (100, 200),
        (150, 250),
    ]

    for page, expected_size in zip(reader.pages, expected_sizes):
        actual_size = (page.mediabox.width, page.mediabox.height)
        assert actual_size == expected_size


def test_reorder_identity(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "reordered.pdf"

    reorder_pages(multipage_pdf, output_file, [1, 2, 3])

    reader = PdfReader(output_file)

    assert len(reader.pages) == 3

    expected_sizes = [
        (100, 200),
        (150, 250),
        (200, 300),
    ]

    for page, expected_size in zip(reader.pages, expected_sizes):
        actual_size = (page.mediabox.width, page.mediabox.height)
        assert actual_size == expected_size


def test_reorder_incomplete_order(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "reordered.pdf"

    with pytest.raises(ValueError):
        reorder_pages(multipage_pdf, output_file, [1, 2])

    assert not output_file.exists()


def test_reorder_duplicate_pages(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "reordered.pdf"

    with pytest.raises(ValueError):
        reorder_pages(multipage_pdf, output_file, [1, 2, 2])

    assert not output_file.exists()


@pytest.mark.parametrize(
    "page_order",
    [[0, 2, 3], [-1, 2, 3], [1, 2, 4]],
)
def test_reorder_invalid_page_numbers(
    multipage_pdf: Path,
    tmp_path: Path,
    page_order: list[int],
) -> None:
    output_file = tmp_path / "reordered.pdf"

    with pytest.raises(ValueError):
        reorder_pages(multipage_pdf, output_file, page_order)

    assert not output_file.exists()


def test_reorder_empty_order(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "reordered.pdf"

    with pytest.raises(ValueError):
        reorder_pages(multipage_pdf, output_file, [])

    assert not output_file.exists()


def test_reorder_prevents_overwrite(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "reordered.pdf"

    reorder_pages(multipage_pdf, output_file, [3, 2, 1])

    original_content = output_file.read_bytes()

    with pytest.raises(FileExistsError):
        reorder_pages(multipage_pdf, output_file, [1, 2, 3])

    assert output_file.read_bytes() == original_content


def test_reorder_allows_overwrite(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "reordered.pdf"

    reorder_pages(multipage_pdf, output_file, [1, 2, 3])

    reorder_pages(
        multipage_pdf,
        output_file,
        [3, 2, 1],
        overwrite=True,
    )

    reader = PdfReader(output_file)

    assert len(reader.pages) == 3

    expected_sizes = [
        (200, 300),
        (150, 250),
        (100, 200),
    ]

    for page, expected_size in zip(reader.pages, expected_sizes):
        actual_size = (page.mediabox.width, page.mediabox.height)
        assert actual_size == expected_size


def test_reorder_protects_input_file(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    original_content = multipage_pdf.read_bytes()

    output_file = tmp_path / "linked.pdf"
    output_file.symlink_to(multipage_pdf)

    with pytest.raises(ValueError):
        reorder_pages(
            multipage_pdf,
            output_file,
            [3, 2, 1],
            overwrite=True,
        )

    assert multipage_pdf.read_bytes() == original_content


def test_reorder_missing_input(
    tmp_path: Path,
) -> None:
    input_file = tmp_path / "missing.pdf"
    output_file = tmp_path / "reordered.pdf"

    with pytest.raises(FileNotFoundError):
        reorder_pages(input_file, output_file, [1])

    assert not output_file.exists()


def test_reorder_privacy_logging(
    multipage_pdf: Path,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    output_file = tmp_path / "reordered.pdf"

    with caplog.at_level(logging.INFO):
        reorder_pages(multipage_pdf, output_file, [3, 1, 2])

    assert "Successfully reordered 3 PDF pages." in caplog.text

    assert multipage_pdf.name not in caplog.text
    assert str(multipage_pdf) not in caplog.text
    assert output_file.name not in caplog.text
    assert str(output_file) not in caplog.text
