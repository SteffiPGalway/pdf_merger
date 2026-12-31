# PrivatePDF

PrivatePDF is an open-source Python library for local PDF processing,
with a focus on privacy and simplicity.

Currently, PrivatePDF supports merging two or more PDF documents
into a single file using [pypdf](https://pypi.org/project/pypdf/).

The project also includes a standalone application for merging PDF
files from an input directory.

All PDF processing takes place locally. Documents are not uploaded
to external services.

## Requirements

- Python 3.10 or newer
- pip
- Bash (for the optional helper script)

## Installation

```bash
git clone https://github.com/SteffiPGalway/pdf_merger.git
cd pdf_merger

python3 -m venv .venv
source .venv/bin/activate

python -m pip install -r requirements.txt
```

## Usage

1. Create an `input` directory in the project root if it does not exist.
2. Place at least two PDF files in the `input` directory.
3. Run the application:

```bash
python merge_pdf.py
```

Alternatively, use the helper script:

```bash
./run_pdf_merger.sh
```

The merged document is saved to:

```text
output/merged.pdf
```

The application does not overwrite an existing output file by default.

## Running Tests

```bash
python -m pip install pytest
python -m pytest
```

## Project Status

Under active development. Additional PDF processing features and Python package distribution are planned.

## License

MIT License. See [LICENSE](LICENSE).
