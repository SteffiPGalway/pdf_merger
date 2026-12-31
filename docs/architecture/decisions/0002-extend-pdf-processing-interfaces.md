# ADR-0002: Extend PDF Processing Interfaces

## Status

Accepted

## Date

2026-12-31

## Context

ADR-0001 established the architectural foundation for
PDF processing in PrivatePDF.

Milestone 2 extends the existing PDF merging functionality
with PDF splitting, page extraction, page rotation and
page reordering.

The new processing functions follow the existing
architectural principles and provide a consistent,
document-oriented public API for the Python library,
PrivatePDF Studio and third-party applications.

## Decision

### Page Numbering Convention

All public PrivatePDF functions that accept page numbers use
one-based page numbering. Page number 1 represents the first
page of a PDF document.

PrivatePDF deliberately uses document-oriented page numbering
rather than Python's conventional zero-based indexing.

The internal implementation converts page numbers to zero-based
indices when interacting with pypdf, hiding implementation
details from the caller.

This design reduces the need for callers to translate between
document page numbers and internal indices and provides a
consistent and intuitive interface across the Python library,
future APIs and PrivatePDF Studio.

### File Path and Overwrite Conventions

All PDF processing functions use `pathlib.Path` to represent
file and directory paths.

Functions that accept multiple input documents use
`Sequence[Path]`, preserving the order specified by the caller.

The caller explicitly specifies the output location.
PrivatePDF does not automatically select output locations
or generate alternative filenames to resolve conflicts.

Overwriting existing output files is disabled by default
(`overwrite=False`) and must be explicitly enabled by the caller.

Original input documents must never be overwritten,
regardless of the overwrite setting.

These conventions provide a consistent file handling model
across the Python library, future APIs and PrivatePDF Studio.

### Error Handling and Data Integrity

All PDF processing functions follow a fail-fast approach.

Processing stops at the first error, and exceptions are
propagated to the caller.

The PDF processing core remains independent of user interfaces.
Each interface is responsible for translating exceptions into
appropriate error messages or responses.

Failed processing operations must preserve original documents
and existing output files and must not leave partial output.

### PDF Splitting

The `split_pdf()` function splits a single PDF document into
individual pages, creating one PDF document per page.

The caller specifies the input file and output directory.

Output filenames follow a deterministic naming convention:

`<original_stem>_page_<page_number>.pdf`

Page numbers start at 1, consistent with the public
PrivatePDF page numbering convention.

The function returns a list of `Path` objects representing
the generated PDF files in their original page order.

The common overwrite, error handling and data integrity
conventions apply.

```python
def split_pdf(
    input_file: Path,
    output_dir: Path,
    *,
    overwrite: bool = False,
) -> list[Path]:
    ...
```

Splitting documents into fixed-size chunks or custom page
ranges is outside the scope of the initial release.

### PDF Page Extraction

The `extract_pages()` function extracts selected pages from
a single PDF document into a new PDF document.

The caller specifies the input file, output file and an
ordered sequence of page numbers.

The function preserves the page order specified by the
caller without automatically sorting the selected pages.

Duplicate page numbers are allowed. Each occurrence
of a page number results in a corresponding page
in the output document.

Page numbers follow the common one-based page numbering
convention.

The function returns `None` because the caller already
knows the output path.

The common overwrite, error handling and data integrity
conventions apply.

```python
def extract_pages(
    input_file: Path,
    output_file: Path,
    pages: Sequence[int],
    *,
    overwrite: bool = False,
) -> None:
    ...
```

### PDF Page Rotation

The `rotate_pages()` function rotates all or selected pages
of a single PDF document.

The caller specifies the input file, output file and
rotation angle.

Supported rotation angles are 90, 180 and 270 degrees
clockwise, relative to the current page orientation.

If no page numbers are specified (`pages=None`), all pages
are rotated. Otherwise, only the specified pages are rotated.

Page numbers follow the common one-based page numbering
convention.

The original page order and page count are preserved.
Unselected pages remain unchanged.

The function returns `None` because the caller already
knows the output path.

The common overwrite, error handling and data integrity
conventions apply.

```python
def rotate_pages(
    input_file: Path,
    output_file: Path,
    rotation: int,
    *,
    pages: Sequence[int] | None = None,
    overwrite: bool = False,
) -> None:
    ...
```

### PDF Page Reordering

The `reorder_pages()` function changes the page order
of a single PDF document.

The caller specifies the input file, output file and
an ordered sequence of page numbers representing the
desired output order.

Every page of the original document must appear exactly
once in the specified sequence.

Omitting or duplicating pages is not permitted.
The original page count is preserved.

Page numbers follow the common one-based page numbering
convention.

Unlike `extract_pages()`, `reorder_pages()` is exclusively
intended to change the order of existing pages without
adding or removing pages.

The function returns `None` because the caller already
knows the output path.

The common overwrite, error handling and data integrity
conventions apply.

```python
def reorder_pages(
    input_file: Path,
    output_file: Path,
    page_order: Sequence[int],
    *,
    overwrite: bool = False,
) -> None:
    ...
```

## Consequences

### Positive

- A consistent, document-oriented public API improves
  usability across different applications.
- Independent processing functions support reusable
  document workflows.
- One-based page numbering simplifies integration
  with user-facing applications.
- Safe defaults protect original documents and
  existing output files.
- A focused initial feature set limits implementation
  complexity.

### Negative

- One-based page numbering requires internal conversion
  when interacting with pypdf.
- Data integrity guarantees require additional validation
  and safe file handling.
- Advanced splitting workflows are not supported in
  the initial release.
