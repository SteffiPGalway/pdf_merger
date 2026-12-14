import logging
import os
from pathlib import Path

from PyPDF2 import PdfMerger

from privatepdf.discovery import check_pdfs


logging.basicConfig(
    filename= 'merge_pdf.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s')

INPUT_DIR = Path("input")
OUTPUT_DIR = "output"
MERGED_FILE = "merged.pdf"


def merge_pdfs(pdf_files: str, input_dir: str, output_dir: str, output_filename: str) -> None:
    '''
    Merge PDF files from the input directory into a single PDF file.
    Logs the process of merging and any errors encountered.
    Args:
        pdf_files (list): List of PDF files to merge.
        input_dir (str): Directory containing the PDF files.
        output_dir (str): Directory to save the merged PDF file.
        output_filename (str): Name of the merged PDF file.
    Returns:
        None
    '''
    merger = PdfMerger()
    logging.info("Starting PDF merge process.")
    for pdf in pdf_files:
        pdf_path = os.path.join(input_dir, pdf)
        try:
            merger.append(pdf_path)
            logging.info(f"Appended '{pdf}' successfully.")
        except Exception as e:
            logging.error(f"Failed to append '{pdf}': {e}")

    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, output_filename)
    try:
        merger.write(output_path)
        logging.info(f"Merged PDF saved to '{output_path}'.")
    except Exception as e:
        logging.error(f"Failed to write merged PDF: {e}")
    finally:
        merger.close()

if __name__ == "__main__":
    pdf_files = check_pdfs(INPUT_DIR)

    if pdf_files:
        merge_pdfs(
            [file.name for file in pdf_files],
            INPUT_DIR,
            OUTPUT_DIR,
            MERGED_FILE,
        )
    else:
        logging.info("No PDF files to merge.")
