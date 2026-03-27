from __future__ import annotations

from pathlib import Path


class OutputValidator:
    def validate(self, document_type: str, input_file: Path, output_file: Path, original_entities: list[dict], extractor):
        exists = output_file.exists()
        output_text = extractor(output_file, document_type) if exists else ""
        residual_hits = sorted(
            {
                entity["text"]
                for entity in original_entities
                if entity["text"] and entity["text"] in output_text
            }
        )
        return {
            "output_exists": exists,
            "output_readable": bool(output_text.strip()) if exists else False,
            "residual_sensitive_values": residual_hits,
            "replacements_logged": bool(original_entities),
            "passed": exists and not residual_hits,
        }
