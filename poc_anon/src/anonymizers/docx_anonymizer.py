from __future__ import annotations

from pathlib import Path

from docx import Document
from presidio_analyzer import RecognizerResult


class DocxAnonymizer:
    def __init__(self, entity_labels: dict[str, str]) -> None:
        self.entity_labels = entity_labels

    def anonymize(self, file_path: Path, output_dir: Path, detections: list[RecognizerResult], source_text: str) -> Path:
        document = Document(file_path)
        replacements = self._build_replacements(source_text, detections)
        self._replace_in_paragraphs(document.paragraphs, replacements)
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    self._replace_in_paragraphs(cell.paragraphs, replacements)

        output_path = output_dir / f"{file_path.stem}_anon.docx"
        document.save(output_path)
        return output_path

    def _build_replacements(self, source_text: str, detections: list[RecognizerResult]) -> dict[str, str]:
        replacements: dict[str, str] = {}
        for detection in sorted(detections, key=lambda item: (item.start, item.end), reverse=True):
            original = source_text[detection.start : detection.end]
            replacement = self.entity_labels.get(detection.entity_type, "[REDACTED]")
            if original.strip():
                replacements[original] = replacement
        return replacements

    def _replace_in_paragraphs(self, paragraphs, replacements: dict[str, str]) -> None:
        for paragraph in paragraphs:
            current_text = paragraph.text
            if not current_text.strip():
                continue
            replaced_text = current_text
            for original, replacement in replacements.items():
                replaced_text = replaced_text.replace(original, replacement)
            if replaced_text != current_text:
                paragraph.text = replaced_text
