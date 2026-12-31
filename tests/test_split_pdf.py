import logging
from pathlib import Path

import pytest
from pypdf import PdfReader

from privatepdf.split import split_pdf


def test_split_pdf(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_dir = tmp_path / "split"

    result = split_pdf(multipage_pdf, output_dir)

    # Verify the number of generated files
    assert len(result) == 3

    # Verify the output filenames
    assert result[0].name == "multipage_page_1.pdf"
    assert result[1].name == "multipage_page_2.pdf"
    assert result[2].name == "multipage_page_3.pdf"

    # Verify the generated pages and their order
    expected_sizes = [
        (100, 200),
        (150, 250),
        (200, 300),
    ]

    for file, expected_size in zip(result, expected_sizes):
        reader = PdfReader(file)
        assert len(reader.pages) == 1

        page = reader.pages[0]

        actual_size = (
            page.mediabox.width,
            page.mediabox.height,
        )

        assert actual_size == expected_size


def test_split_pdf_prevents_overwrite(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_dir = tmp_path / "split"

    split_pdf(multipage_pdf, output_dir)

    with pytest.raises(FileExistsError):
        split_pdf(multipage_pdf, output_dir)


def test_split_pdf_allows_overwrite(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    output_dir = tmp_path / "split"

    original_result = split_pdf(multipage_pdf, output_dir)

    original_result[0].write_bytes(b"Old content")

    result = split_pdf(
        multipage_pdf,
        output_dir,
        overwrite=True,
    )

    assert result == original_result

    reader = PdfReader(result[0])
    assert len(reader.pages) == 1


def test_split_pdf_protects_input_file(
    multipage_pdf: Path,
    tmp_path: Path,
) -> None:
    original_content = multipage_pdf.read_bytes()

    output_dir = tmp_path / "split"
    output_dir.mkdir()

    output_file = output_dir / "multipage_page_1.pdf"
    output_file.symlink_to(multipage_pdf)

    with pytest.raises(ValueError):
        split_pdf(
            multipage_pdf,
            output_dir,
            overwrite=True,
        )

    assert multipage_pdf.read_bytes() == original_content


def test_split_pdf_missing_input(
    tmp_path: Path,
) -> None:
    input_file = tmp_path / "missing.pdf"
    output_dir = tmp_path / "split"

    with pytest.raises(FileNotFoundError):
        split_pdf(input_file, output_dir)

    assert not output_dir.exists()


def test_split_pdf_privacy_logging(
    multipage_pdf: Path,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    output_dir = tmp_path / "split"

    with caplog.at_level(logging.INFO):
        result = split_pdf(multipage_pdf, output_dir)

    assert "Successfully split PDF into 3 files." in caplog.text

    assert multipage_pdf.name not in caplog.text
    assert str(multipage_pdf) not in caplog.text
    assert str(output_dir) not in caplog.text

    for file in result:
        assert file.name not in caplog.text
        assert str(file) not in caplog.text
