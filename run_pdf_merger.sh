#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cd "$SCRIPT_DIR" || exit 1

source "$SCRIPT_DIR/.venv/bin/activate" || exit 1

python merge_pdf.py "$@"
