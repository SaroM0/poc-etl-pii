from __future__ import annotations

from pathlib import Path


def ensure_directories(base_dir: Path) -> None:
    for relative in ["input_docs", "output_docs", "logs", "config", "samples"]:
        (base_dir / relative).mkdir(parents=True, exist_ok=True)


def classify_file(file_path: Path) -> str:
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        return "pdf"
    if suffix == ".docx":
        return "docx"
    return "unsupported"


def iter_supported_files(input_dir: Path):
    if not input_dir.exists():
        return []
    return sorted(
        file_path
        for file_path in input_dir.iterdir()
        if file_path.is_file() and classify_file(file_path) in {"pdf", "docx"}
    )
