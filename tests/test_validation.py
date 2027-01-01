import pytest

from privatepdf._validation import (
    validate_input_protection,
    validate_overwrite,
    validate_page_range,
)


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
