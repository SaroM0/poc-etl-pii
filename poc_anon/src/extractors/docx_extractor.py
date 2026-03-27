from __future__ import annotations

from pathlib import Path

from docx import Document


class DocxExtractor:
    def extract(self, file_path: Path) -> dict:
        document = Document(file_path)
        paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
        table_cells = []
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        table_cells.append(cell.text)
        all_chunks = paragraphs + table_cells
        return {
            "text": "\n".join(all_chunks),
            "paragraphs": paragraphs,
            "table_cells": table_cells,
        }
