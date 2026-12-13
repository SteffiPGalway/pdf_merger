# ADR-0001: Define PDF Processing Interfaces

## Status

Accepted

## Date

2026-12-13

## Context

The current Python application merges PDF files from a single input
directory. The existing implementation couples PDF processing to a
directory-based input model, limiting its flexibility and reusability.

The PDF processing logic should be reusable across the CLI, REST API,
and future document workflows. It should support documents from different
directories while preserving input order and protecting original documents
from unintended modifications.

The architecture should remain modular, extensible, and independent of
user interfaces and deployment models.

## Decision

### File Discovery

File discovery is separated from PDF processing.

The `check_pdfs()` function accepts a directory as a `pathlib.Path`
object and returns a list of `Path` objects representing the discovered
PDF files.

Files are identified by their case-insensitive `.pdf` extension.
Directories are excluded, and original filenames are preserved.
Document content validation is handled separately.

The resulting paths can be passed directly to PDF processing functions.

```python
def check_pdfs(input_dir: Path) -> list[Path]:
    ...
```

### PDF Merging

The `merge_pdfs()` function accepts an ordered sequence of at least two
PDF file paths and an explicit output path.

Input files may originate from different directories. The function
preserves the order specified by the caller and allows duplicate input
files.

The function returns `None` because the caller already knows the output
path.

```python
def merge_pdfs(
    input_files: Sequence[Path],
    output_file: Path,
    *,
    overwrite: bool = False,
) -> None:
    ...
```

### Error Handling

The `merge_pdfs()` function raises a `ValueError` if fewer than two
input files are provided.

Processing stops at the first error, and the exception is propagated
to the caller.

The PDF processing core remains independent of user interfaces.
Each interface is responsible for translating exceptions into
appropriate error messages or responses.

### Data Integrity

Input files must never be overwritten, regardless of the `overwrite`
setting.

Overwriting existing output files is disabled by default
(`overwrite=False`). If the output file already exists, the function
raises a `FileExistsError` unless `overwrite=True` is explicitly specified.

Failed merge operations must preserve existing files and leave no
partial output.

The caller is responsible for specifying an alternative output path
when necessary.

## Alternatives Considered

### String-Based Paths and os.path

We chose `pathlib.Path` over string-based paths and `os.path` because
it provides a more readable and maintainable interface for file system
operations.

Path objects encapsulate path-related functionality and provide a
consistent API across operating systems.

### List vs. Sequence

We chose `Sequence[Path]` over `list[Path]` because the function does
not need to modify the input collection. This allows callers to pass
both lists and tuples while preserving the input order.

Depending on an abstract interface rather than a concrete collection
type improves flexibility and reduces coupling.

### Return Value

We chose `None` because the caller already knows the output path.
Returning a `Path` object would therefore be redundant.

A structured return value could be introduced in the future if callers
require additional information, such as the number of processed documents
and pages.

### Error Handling Strategy

We chose a fail-fast approach to prevent incomplete output documents
and protect data integrity.

Logging errors and continuing processing could result in incomplete
documents that appear to have been generated successfully.

Exceptions are propagated to the caller, which is responsible for
handling them appropriately.

### Overwrite Strategy

Overwriting is disabled by default to prevent accidental data loss.
The caller can explicitly set `overwrite=True` to allow existing output
files to be replaced.

Automatically generating alternative filenames could lead to unexpected
behaviour and inconsistent naming conventions. The caller is therefore
responsible for selecting an alternative output path when necessary.

## Consequences

### Positive

- Separating responsibilities improves maintainability, testability,
  and extensibility.
- The PDF processing core can be reused across different user interfaces
  and document workflows.
- Clearly defined interfaces reduce coupling between components.
- Safe defaults help prevent accidental data loss.
- Preserving input order and original documents improves reliability
  and data integrity.
- The modular architecture facilitates future extensions and integrations.

### Negative

- Existing callers must be adapted to the new interfaces.
- A single invalid document causes the entire merge operation to fail.
- Protecting existing files requires additional validation and file
  handling logic.
  