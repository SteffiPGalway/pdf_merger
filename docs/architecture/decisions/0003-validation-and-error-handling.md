# ADR 0003 – Validation, Error Handling and Safe Output Writing

## Status

Accepted

## Date

2027-01-01

## Context

PrivatePDF provides a high-level, document-oriented Python API for PDF processing, built on top of pypdf.

The core PDF processing operations have been implemented as part of Milestone 2:

- Merge
- Split
- Extract
- Rotate
- Reorder

The existing implementations contain basic parameter validation, overwrite protection and input document protection. However, validation logic is duplicated across modules, parameter types are not consistently validated, and output documents are written directly to their final destinations.

PrivatePDF aims to provide reliable, privacy-conscious document processing for business applications. Consistent validation, predictable error handling and document integrity are therefore important architectural requirements.

## Decision

### 1. Shared Validation

Common validation logic shall be centralised and reused across PDF processing operations.

Shared responsibilities include:

- Input file validation
- Path validation
- Parameter type validation
- Page number validation
- Input document protection
- Overwrite protection

Operation-specific business rules shall remain within their respective processing modules.

### 2. Input PDF Validation

PrivatePDF shall accept existing, regular files containing readable PDF documents with at least one page.

The following input documents shall be rejected:

- Missing files
- Directories
- Empty files
- Files containing invalid PDF content
- Unprocessable or corrupted PDF documents
- PDF documents without pages
- Encrypted PDF documents

PrivatePDF shall rely on pypdf for PDF parsing and structural validation rather than implementing its own PDF parser.

Full PDF standard compliance validation is outside the scope of the initial release.

Password handling and PDF decryption are deferred to a future release.

### 3. Strict Parameter Validation

PrivatePDF shall enforce the documented parameter types at runtime.

| Parameter | Accepted Type |
|---|---|
| input_file | pathlib.Path |
| input_files | Sequence of pathlib.Path |
| output_file | pathlib.Path |
| output_dir | pathlib.Path |
| overwrite | bool |
| pages | Sequence of int |
| page_order | Sequence of int |
| rotation | int |

Additional rules:

- Implicit type conversion shall not be performed.
- Strings and bytes shall not be accepted as document or page sequences.
- Floating-point numbers and boolean values shall not be accepted as page numbers or rotation angles.
- None shall be accepted as the page selection only for page rotation.
- One-based page numbering shall remain part of the public API.

Application-specific input conversion shall remain the responsibility of the calling application.

### 4. Hybrid Exception Handling Strategy

PrivatePDF shall use a combination of standard Python exceptions and custom document-specific exceptions.

#### Standard Python Exceptions

| Exception | Purpose |
|---|---|
| TypeError | Invalid parameter type |
| ValueError | Invalid parameter value |
| FileNotFoundError | Missing input file |
| FileExistsError | Existing output file when overwriting is disabled |
| PermissionError | Insufficient filesystem permissions |
| IsADirectoryError | Directory provided instead of a file |

Other relevant filesystem exceptions may propagate where appropriate.

#### PrivatePDF Exceptions

The following custom exception hierarchy shall be introduced:

- PrivatePDFError
  - PDFValidationError
    - InvalidPDFError
    - EncryptedPDFError
  - PDFOutputError
    - PDFWriteError

Custom exceptions shall be implemented in a dedicated exceptions module and exposed through the public package API.

The precise mapping of underlying pypdf exceptions shall be verified during implementation.

PrivatePDF shall not implement application-specific error messages, user interface behaviour or automatic retries.

### 5. Safe Output Writing

PDF documents shall not be written directly to their final destinations.

Instead, output documents shall first be written to temporary files located on the same filesystem as their intended destinations.

Final output files shall only be published after successful writing.

The implementation shall:

- Preserve original input documents.
- Preserve existing output documents when processing fails before publication.
- Respect the overwrite parameter.
- Prevent unintended replacement of existing output files.
- Use atomic filesystem operations where supported.
- Clean up temporary files after successful processing and recoverable failures.

The overwrite-disabled publication mechanism shall not rely solely on an earlier existence check.

### 6. Multiple Output Documents

PDF splitting shall use transaction-like processing.

The operation shall be divided into the following phases:

1. Prepare and validate all output destinations.
2. Generate all output documents as temporary files.
3. Publish the completed output documents.
4. Attempt rollback if publication fails.
5. Clean up temporary files and temporary backups where safe.

Existing output documents shall be protected through an appropriate backup and recovery strategy when overwriting is enabled.

Recovery data shall not be discarded if rollback fails and the data is still required to restore existing documents.

The implementation shall aim to preserve consistency across the entire split operation.

However, ordinary filesystem operations cannot guarantee a fully atomic transaction across multiple independent files.

### 7. Privacy-Conscious Processing

PrivatePDF shall follow data minimisation principles throughout document processing.

The implementation shall:

- Process documents locally without requiring external cloud services.
- Avoid logging document contents, filenames, full file paths or sensitive document metadata in its own log messages.
- Limit operational logging to relevant technical information.
- Use privacy-conscious custom exception messages.
- Generate temporary filenames without sensitive document information.
- Create temporary files with restrictive access permissions.
- Avoid unnecessary copies of input documents.
- Remove temporary processing files when they are no longer required.

Logging and exception behaviour originating from third-party dependencies shall be reviewed during implementation.

PrivatePDF cannot guarantee the absence of sensitive information in all third-party logs, standard filesystem exceptions or diagnostic tracebacks.

Temporary file cleanup cannot be guaranteed following abrupt process termination, operating system failure or power loss.

These technical privacy measures do not constitute a guarantee of regulatory compliance.

### 8. Internal Module Structure

The proposed internal module structure is:

- `_validation.py`: Shared validation logic
- `_output.py`: Safe output writing and publication
- `exceptions.py`: Custom PrivatePDF exceptions

The exact internal function interfaces shall be defined during implementation.

The existing document processing modules shall remain responsible for their respective PDF operations.

Internal implementation modules shall not become part of the officially supported public package API.

The existing five public processing functions shall retain their documented signatures and document-oriented behaviour.

## Alternatives Considered

### Flexible Parameter Conversion

Automatically converting strings and other compatible values into the required parameter types.

Rejected in favour of a clear and predictable API contract.

### Standard Python Exceptions Only

Using standard Python exceptions without introducing document-specific exceptions.

Rejected because custom exceptions provide additional value for business application integration and reduce direct dependency on pypdf-specific error handling.

### Custom Exceptions Only

Replacing all standard Python exceptions with PrivatePDF-specific exceptions.

Rejected to avoid unnecessary abstraction and preserve established Python conventions.

### Direct Output Writing

Writing PDF documents directly to their final destinations.

Rejected because failed write operations may damage existing output documents or leave incomplete files.

### Independent File Writing for PDF Splitting

Publishing each generated PDF immediately after successful writing.

Rejected in favour of transaction-like processing to improve consistency across multiple output documents.

## Consequences

### Positive

- Consistent validation across processing operations
- Reduced duplication of validation logic
- Predictable public API behaviour
- Improved document integrity
- Improved protection against accidental data loss
- Privacy-conscious operational logging
- More structured error handling for business applications
- Reduced exposure to pypdf-specific exceptions

### Negative

- Additional implementation complexity
- Additional validation and regression tests
- Temporary disk space requirements
- More complex recovery logic for operations producing multiple files
- Filesystem-dependent limitations on atomic publication and rollback

## Scope

This decision applies to Milestone 3 – Validation & Error Handling.

The following capabilities remain outside the scope of the initial PrivatePDF release:

- PDF encryption and decryption
- Password management
- Advanced document validation
- Template-based PDF generation
- Graphical user interfaces
- Web application functionality
- Full multi-file ACID transactions

## Related Decisions

- ADR 0001 – PDF Processing Interfaces
- ADR 0002 – Extended PDF Processing Interfaces
