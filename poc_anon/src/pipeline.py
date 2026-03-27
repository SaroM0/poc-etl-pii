from __future__ import annotations

import json
import time
from collections import Counter
from pathlib import Path
from typing import Any

from poc_anon.src.anonymizers.docx_anonymizer import DocxAnonymizer
from poc_anon.src.anonymizers.pdf_anonymizer import PdfAnonymizer
from poc_anon.src.detectors.presidio_detector import CombinedPiiDetector
from poc_anon.src.extractors.docx_extractor import DocxExtractor
from poc_anon.src.extractors.pdf_extractor import PdfExtractor
from poc_anon.src.validators.validator import OutputValidator
from poc_anon.src.utils.file_utils import classify_file, iter_supported_files


class PiiPipeline:
    def __init__(self, base_dir: Path, logger) -> None:
        self.base_dir = base_dir
        self.logger = logger
        self.config = json.loads((base_dir / "config" / "entities.json").read_text(encoding="utf-8"))
        self.detector = CombinedPiiDetector(self.config)
        self.pdf_extractor = PdfExtractor()
        self.docx_extractor = DocxExtractor()
        self.pdf_anonymizer = PdfAnonymizer(self.config["entity_labels"])
        self.docx_anonymizer = DocxAnonymizer(self.config["entity_labels"])
        self.validator = OutputValidator()

    def run(self, input_dir: Path) -> dict[str, Any]:
        input_dir = Path(input_dir)
        documents = list(iter_supported_files(input_dir))
        rejected = [
            path.name
            for path in input_dir.iterdir()
            if path.is_file() and classify_file(path) == "unsupported"
        ] if input_dir.exists() else []

        reports: list[dict[str, Any]] = []
        type_counter: Counter[str] = Counter()
        elapsed_values: list[float] = []

        for file_path in documents:
            report = self.process_document(file_path)
            reports.append(report)
            elapsed_values.append(report["elapsed_seconds"])
            if report["status"] == "success":
                for entity in report["entities_detected"]:
                    type_counter[entity["type"]] += 1

        summary = {
            "processed_documents": len(documents),
            "successful_documents": sum(1 for report in reports if report["status"] == "success"),
            "failed_documents": sum(1 for report in reports if report["status"] != "success"),
            "rejected_documents": rejected,
            "entities_detected_by_type": dict(type_counter),
            "average_seconds_per_document": round(sum(elapsed_values) / len(elapsed_values), 4)
            if elapsed_values
            else 0.0,
            "validation_pass_rate": round(
                sum(1 for report in reports if report.get("validation", {}).get("passed")) / len(reports),
                4,
            )
            if reports
            else 0.0,
            "reports": [report["report_file"] for report in reports],
        }
        summary_path = self.base_dir / "logs" / "run_summary.json"
        summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
        self.logger.info("Run summary written to %s", summary_path)
        return summary

    def process_document(self, file_path: Path) -> dict[str, Any]:
        started_at = time.perf_counter()
        document_type = classify_file(file_path)
        output_dir = self.base_dir / "output_docs"
        errors: list[str] = []

        report: dict[str, Any] = {
            "input_file": file_path.name,
            "document_type": document_type,
            "status": "success",
            "errors": errors,
            "entities_detected": [],
        }

        try:
            extraction = self._extract(file_path, document_type)
            detections = self.detector.detect(extraction["text"])
            report["entities_detected"] = [
                self.detector.serialize_result(result, extraction["text"]) for result in detections
            ]

            anonymized_text = self.detector.anonymize_text(extraction["text"], detections)
            output_file = self._anonymize(
                file_path=file_path,
                document_type=document_type,
                extraction=extraction,
                detections=detections,
                anonymized_text=anonymized_text,
                output_dir=output_dir,
            )

            validation = self.validator.validate(
                document_type=document_type,
                input_file=file_path,
                output_file=output_file,
                original_entities=report["entities_detected"],
                extractor=self._extract_text_only,
            )
            report["validation"] = validation
            report["output_file"] = output_file.name
            report["output_path"] = str(output_file)
        except Exception as exc:  # pragma: no cover - defensive for batch runs
            report["status"] = "failed"
            errors.append(str(exc))
            self.logger.exception("Failed to process %s", file_path)

        report["elapsed_seconds"] = round(time.perf_counter() - started_at, 4)
        report_path = output_dir / f"{file_path.stem}_report.json"
        report["report_file"] = report_path.name
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        self.logger.info("Processed %s with status=%s", file_path.name, report["status"])
        return report

    def _extract(self, file_path: Path, document_type: str) -> dict[str, Any]:
        if document_type == "pdf":
            return self.pdf_extractor.extract(file_path)
        if document_type == "docx":
            return self.docx_extractor.extract(file_path)
        raise ValueError(f"Unsupported document type: {document_type}")

    def _extract_text_only(self, file_path: Path, document_type: str) -> str:
        return self._extract(file_path, document_type)["text"]

    def _anonymize(
        self,
        file_path: Path,
        document_type: str,
        extraction: dict[str, Any],
        detections: list[Any],
        anonymized_text: str,
        output_dir: Path,
    ) -> Path:
        if document_type == "pdf":
            return self.pdf_anonymizer.anonymize(
                file_path,
                output_dir,
                detections,
                anonymized_text,
                extraction["text"],
            )
        if document_type == "docx":
            return self.docx_anonymizer.anonymize(file_path, output_dir, detections, extraction["text"])
        raise ValueError(f"Unsupported document type: {document_type}")
