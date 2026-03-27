from __future__ import annotations

from pathlib import Path

import fitz
from presidio_analyzer import RecognizerResult


class PdfAnonymizer:
    def __init__(self, entity_labels: dict[str, str]) -> None:
        self.entity_labels = entity_labels

    def anonymize(
        self,
        file_path: Path,
        output_dir: Path,
        detections: list[RecognizerResult],
        anonymized_text: str,
        source_text: str,
    ) -> Path:
        output_path = output_dir / f"{file_path.stem}_anon.pdf"
        txt_output = output_dir / f"{file_path.stem}_anon.txt"

        with fitz.open(file_path) as document:
            for page in document:
                for detection in detections:
                    snippet = source_text[detection.start : detection.end].strip()
                    if not snippet:
                        continue
                    for rect in page.search_for(snippet):
                        page.add_redact_annot(rect, text=self.entity_labels.get(detection.entity_type, "[REDACTED]"))
                page.apply_redactions()
            document.save(output_path)

        txt_output.write_text(anonymized_text, encoding="utf-8")
        return output_path
