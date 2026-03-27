from __future__ import annotations

from pathlib import Path

import fitz


class PdfExtractor:
    def extract(self, file_path: Path) -> dict:
        pages: list[dict] = []
        chunks: list[str] = []
        with fitz.open(file_path) as document:
            for page_number, page in enumerate(document, start=1):
                text = page.get_text("text")
                pages.append({"page_number": page_number, "text": text})
                chunks.append(text)
        return {"text": "\n".join(chunks), "pages": pages}
