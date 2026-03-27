from __future__ import annotations

from pathlib import Path

import fitz
from docx import Document

from poc_anon.src.utils.file_utils import ensure_directories


def create_docx_sample(path: Path) -> None:
    document = Document()
    document.add_heading("Hoja de vida", level=1)
    document.add_paragraph("Juan Perez vive en Bogota y trabaja como analista.")
    document.add_paragraph("Correo: juan.perez@example.com")
    document.add_paragraph("Telefono: +57 310 555 7788")
    document.add_paragraph("Cedula: CC 1234567890")
    document.save(path)


def create_pdf_sample(path: Path) -> None:
    document = fitz.open()
    page = document.new_page()
    lines = [
        "Contrato de prestacion de servicios",
        "Firmado por Maria Gomez",
        "Correo: maria.gomez@example.com",
        "Telefono: 320-444-9988",
        "Documento: CE 987654321",
    ]
    page.insert_text((72, 72), "\n".join(lines), fontsize=12)
    document.save(path)


def main() -> None:
    base_dir = Path.cwd() / "poc_anon"
    ensure_directories(base_dir)
    create_docx_sample(base_dir / "samples" / "sample_profile.docx")
    create_pdf_sample(base_dir / "samples" / "sample_contract.pdf")
    create_docx_sample(base_dir / "input_docs" / "sample_profile.docx")
    create_pdf_sample(base_dir / "input_docs" / "sample_contract.pdf")


if __name__ == "__main__":
    main()
