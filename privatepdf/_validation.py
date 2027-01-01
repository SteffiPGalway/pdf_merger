from collections.abc import Sequence
from pathlib import Path


def validate_input_protection(
    input_files: Sequence[Path],
    output_file: Path,
) -> None:
    if output_file in input_files:
        raise ValueError("Output file must not be an input file.")

    if not output_file.exists():
        return

    for pdf_path in input_files:
        if output_file.samefile(pdf_path):
            raise ValueError("Output file must not be an input file.")


def validate_overwrite(
    output_file: Path,
    *,
    overwrite: bool = False,
) -> None:
    if output_file.exists() and not overwrite:
        raise FileExistsError("Output file already exists.")


def validate_page_range(
    pages: Sequence[int],
    total_pages: int,
) -> None:
    for page_number in pages:
        if page_number < 1 or page_number > total_pages:
            raise ValueError("Page number out of range.")
