from pathlib import Path

import pytest

from privatepdf import (
    extract_pages,
    merge_pdfs,
    reorder_pages,
    rotate_pages,
    split_pdf,
)

OPERATIONS = {
    "merge": merge_pdfs,
    "split": split_pdf,
    "extract": extract_pages,
    "rotate": rotate_pages,
    "reorder": reorder_pages,
}


def build_parameters(
    operation: str,
    input_file: Path,
    output_dir: Path,
) -> dict:
    """Build valid parameters for the selected PDF operation."""
    output_file = output_dir / "result.pdf"

    parameters = {
        "input_file": input_file,
        "output_file": output_file,
        "overwrite": False,
    }

    if operation == "merge":
        del parameters["input_file"]
        parameters["input_files"] = [input_file, input_file]

    elif operation == "split":
        del parameters["output_file"]
        parameters["output_dir"] = output_dir

    elif operation == "extract":
        parameters["pages"] = [1]

    elif operation == "rotate":
        parameters["rotation"] = 90
        parameters["pages"] = [1]

    elif operation == "reorder":
        parameters["page_order"] = [1]

    return parameters


@pytest.mark.parametrize(
    "operation, parameter_name, invalid_value",
    [
        # Invalid input path types
        ("merge", "input_files", ["document.pdf", "other.pdf"]),
        ("split", "input_file", "document.pdf"),
        ("extract", "input_file", "document.pdf"),
        ("rotate", "input_file", "document.pdf"),
        ("reorder", "input_file", "document.pdf"),
        # Invalid output path types
        ("merge", "output_file", "result.pdf"),
        ("split", "output_dir", "output"),
        ("extract", "output_file", "result.pdf"),
        ("rotate", "output_file", "result.pdf"),
        ("reorder", "output_file", "result.pdf"),
        # Invalid overwrite types
        ("merge", "overwrite", 1),
        ("split", "overwrite", 1),
        ("extract", "overwrite", 1),
        ("rotate", "overwrite", 1),
        ("reorder", "overwrite", 1),
        # Invalid sequence types
        ("merge", "input_files", None),
        ("extract", "pages", None),
        ("rotate", "pages", "123"),
        ("reorder", "page_order", None),
        # Invalid sequence elements
        ("merge", "input_files", [Path("document.pdf"), 123]),
        ("extract", "pages", [1, "2"]),
        ("rotate", "pages", [True]),
        ("reorder", "page_order", [1, 2.0]),
        # Invalid rotation type
        ("rotate", "rotation", 90.0),
    ],
)
def test_operation_rejects_invalid_parameter_type(
    operation,
    parameter_name,
    invalid_value,
    tmp_path,
):
    input_file = tmp_path / "document.pdf"
    output_dir = tmp_path / "output"

    parameters = build_parameters(
        operation,
        input_file,
        output_dir,
    )

    parameters[parameter_name] = invalid_value

    with pytest.raises(TypeError, match=parameter_name):
        OPERATIONS[operation](**parameters)

    assert not output_dir.exists()
