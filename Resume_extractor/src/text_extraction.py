
from pathlib import Path

import pymupdf
from docx import Document


def extract_pdf(file_path):
    """
    Extract text from all pages of a PDF file.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    try:
        extracted_pages = []

        with pymupdf.open(file_path) as pdf:

            if pdf.needs_pass:
                raise ValueError(
                    "This PDF is password-protected and cannot be read."
                )

            for page_number, page in enumerate(pdf, start=1):
                page_text = page.get_text("text", sort=True)

                if page_text.strip():
                    extracted_pages.append(page_text.strip())

        return "\n\n".join(extracted_pages)

    except ValueError:
        raise

    except Exception as error:
        raise RuntimeError(
            f"Could not extract text from PDF: {error}"
        ) from error


def extract_docx(file_path):
    """
    Extract text from DOCX paragraphs, tables, headers and footers.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    try:
        document = Document(file_path)
        extracted_text = []

        # Extract document paragraphs
        for paragraph in document.paragraphs:
            text = paragraph.text.strip()

            if text:
                extracted_text.append(text)

        # Extract table content
        for table in document.tables:
            for row in table.rows:
                row_text = [
                    cell.text.strip()
                    for cell in row.cells
                    if cell.text.strip()
                ]

                if row_text:
                    extracted_text.append(" | ".join(row_text))

        # Extract headers and footers
        for section in document.sections:

            for paragraph in section.header.paragraphs:
                text = paragraph.text.strip()

                if text:
                    extracted_text.append(text)

            for paragraph in section.footer.paragraphs:
                text = paragraph.text.strip()

                if text:
                    extracted_text.append(text)

        return "\n".join(extracted_text)

    except Exception as error:
        raise RuntimeError(
            f"Could not extract text from DOCX: {error}"
        ) from error


def extract_resume_text(file_path):
    """
    Identify the file format and extract resume text.
    Supports PDF and DOCX.
    """

    if not file_path:
        raise ValueError("Please provide a resume file path.")

    file_path = Path(str(file_path).strip().strip('"').strip("'"))

    extension = file_path.suffix.lower()

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if extension == ".pdf":
        text = extract_pdf(file_path)

    elif extension == ".docx":
        text = extract_docx(file_path)

    else:
        raise ValueError(
            "Unsupported file format. Please upload a PDF or DOCX file."
        )

    if not text.strip():
        raise ValueError(
            "No readable text was found. "
            "The PDF may be scanned and require OCR."
        )

    return text.strip()
