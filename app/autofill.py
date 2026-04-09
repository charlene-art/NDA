from __future__ import annotations

from pathlib import Path

from docx import Document
from pypdf import PdfReader, PdfWriter


PLACEHOLDER_MAP = {
    "{{COMPANY_NAME}}": "company_name",
    "{{SIGNER_NAME}}": "signer_name",
    "{{SIGNER_TITLE}}": "signer_title",
    "{{EFFECTIVE_DATE}}": "effective_date",
}

PDF_FIELD_MAP = {
    "company_name": "company_name",
    "signer_name": "signer_name",
    "signer_title": "signer_title",
    "effective_date": "effective_date",
}


def autofill_document(input_path: Path, output_path: Path, values: dict[str, str]) -> bool:
    suffix = input_path.suffix.lower()
    if suffix == ".docx":
        _fill_docx(input_path, output_path, values)
        return True
    if suffix == ".pdf":
        return _fill_pdf_form(input_path, output_path, values)
    return False


def _fill_docx(input_path: Path, output_path: Path, values: dict[str, str]) -> None:
    doc = Document(input_path)

    for paragraph in doc.paragraphs:
        text = paragraph.text
        for placeholder, key in PLACEHOLDER_MAP.items():
            text = text.replace(placeholder, values.get(key, ""))
        if paragraph.text != text:
            paragraph.text = text

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                text = cell.text
                for placeholder, key in PLACEHOLDER_MAP.items():
                    text = text.replace(placeholder, values.get(key, ""))
                if cell.text != text:
                    cell.text = text

    doc.save(output_path)


def _fill_pdf_form(input_path: Path, output_path: Path, values: dict[str, str]) -> bool:
    reader = PdfReader(str(input_path))
    writer = PdfWriter()

    for page in reader.pages:
        writer.add_page(page)

    has_fields = bool(reader.get_fields())
    if not has_fields:
        return False

    pdf_values: dict[str, str] = {}
    for field_name, values_key in PDF_FIELD_MAP.items():
        pdf_values[field_name] = values.get(values_key, "")

    writer.update_page_form_field_values(writer.pages[0], pdf_values)

    # Ensure forms remain visible after save in many viewers.
    writer.set_need_appearances_writer(True)

    with output_path.open("wb") as handle:
        writer.write(handle)

    return True
