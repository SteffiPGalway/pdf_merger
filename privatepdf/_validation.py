import stat
from collections.abc import Sequence
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import (
    FileNotDecryptedError,
    ParseError,
    PdfReadError,
)

from privatepdf.exceptions import EncryptedPDFError, InvalidPDFError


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


def validate_input_file(input_file: Path) -> None:
    file_stat = input_file.stat()

    if stat.S_ISDIR(file_stat.st_mode):
        raise IsADirectoryError("Input path is a directory.")

    if not stat.S_ISREG(file_stat.st_mode):
        raise InvalidPDFError("Input path is not a regular file.")

    if file_stat.st_size == 0:
        raise InvalidPDFError("Input file is empty.")


def validate_pdf_content(input_file: Path) -> PdfReader:
    reader = None
    validation_successful = False

    try:
        reader = PdfReader(input_file)

        if reader.is_encrypted:
            raise EncryptedPDFError("Encrypted PDF documents are not supported.")

        if len(reader.pages) == 0:
            raise InvalidPDFError("PDF document contains no pages.")

        validation_successful = True
        return reader

    except FileNotDecryptedError:
        raise EncryptedPDFError("Encrypted PDF documents are not supported.") from None

    except (PdfReadError, ParseError):
        raise InvalidPDFError("Input file is not a valid or processable PDF.") from None

    finally:
        if reader is not None and not validation_successful:
            reader.close()


def validate_path_type(
    value: object,
    parameter_name: str,
) -> None:
    """Validate that the parameter is a Path object."""
    if not isinstance(value, Path):
        raise TypeError(f"{parameter_name} must be a Path object.")


def validate_sequence_type(
    value: object,
    parameter_name: str,
) -> None:
    """Validate that the parameter is an allowed sequence."""
    if not isinstance(value, Sequence):
        raise TypeError(f"{parameter_name} must be a sequence.")

    if isinstance(value, (str, bytes)):
        raise TypeError(f"{parameter_name} must not be a string or bytes.")


def validate_integer_type(
    value: object,
    parameter_name: str,
) -> None:
    """Validate that the parameter is an integer, excluding booleans."""
    if not isinstance(value, int):
        raise TypeError(f"{parameter_name} must be an integer.")

    if isinstance(value, bool):
        raise TypeError(f"{parameter_name} must not be a bool.")


def validate_boolean_type(
    value: object,
    parameter_name: str,
) -> None:
    """Validate that the parameter is a boolean."""
    if not isinstance(value, bool):
        raise TypeError(f"{parameter_name} must be a bool.")
