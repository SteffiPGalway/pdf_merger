import logging
from pathlib import Path

from privatepdf.discovery import check_pdfs
from privatepdf.merge import merge_pdfs

logging.basicConfig(
    filename="merge_pdf.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

INPUT_DIR = Path("input")
OUTPUT_DIR = Path("output")
MERGED_FILE = "merged.pdf"
OUTPUT_FILE = OUTPUT_DIR / MERGED_FILE

if __name__ == "__main__":
    pdf_files = check_pdfs(INPUT_DIR)

    if len(pdf_files) >= 2:
        merge_pdfs(pdf_files, OUTPUT_FILE)
    else:
        logging.info("At least two PDF files are required for merging.")
