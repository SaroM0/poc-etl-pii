from __future__ import annotations

import spacy
from presidio_analyzer import RecognizerResult
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

from poc_anon.src.detectors.custom_rules import build_pattern_recognizers


class CombinedPiiDetector:
    def __init__(self, config: dict) -> None:
        self.config = config
        self.labels = config["entity_labels"]
        self.pattern_recognizers = build_pattern_recognizers(config)
        self.anonymizer = AnonymizerEngine()
        self.nlp = self._build_name_ruler(config)

    def detect(self, text: str) -> list[RecognizerResult]:
        results: list[RecognizerResult] = []
        for recognizer in self.pattern_recognizers:
            results.extend(recognizer.analyze(text=text, entities=[recognizer.supported_entities[0]]))
        results.extend(self._detect_persons(text))
        return self._dedupe(results, text)

    def anonymize_text(self, text: str, detections: list[RecognizerResult]) -> str:
        operators = {
            entity: OperatorConfig("replace", {"new_value": replacement})
            for entity, replacement in self.labels.items()
        }
        anonymized = self.anonymizer.anonymize(text=text, analyzer_results=detections, operators=operators)
        return anonymized.text

    def serialize_result(self, result: RecognizerResult, text: str) -> dict[str, str | float | int]:
        replacement = self.labels.get(result.entity_type, "[REDACTED]")
        return {
            "type": result.entity_type,
            "text": text[result.start : result.end],
            "start": result.start,
            "end": result.end,
            "score": round(float(result.score), 4),
            "replacement": replacement,
        }

    def _build_name_ruler(self, config: dict):
        nlp = spacy.blank("es")
        ruler = nlp.add_pipe("entity_ruler", config={"overwrite_ents": True})
        patterns = [{"label": "PERSON", "pattern": name} for name in config.get("seed_names", [])]
        patterns.extend(
            [
                {
                    "label": "PERSON",
                    "pattern": [{"IS_TITLE": True, "LENGTH": {">=": 2}}, {"IS_TITLE": True, "LENGTH": {">=": 2}}],
                },
                {
                    "label": "PERSON",
                    "pattern": [
                        {"IS_TITLE": True, "LENGTH": {">=": 2}},
                        {"IS_TITLE": True, "LENGTH": {">=": 2}},
                        {"IS_TITLE": True, "LENGTH": {">=": 2}},
                    ],
                },
            ]
        )
        ruler.add_patterns(patterns)
        return nlp

    def _detect_persons(self, text: str) -> list[RecognizerResult]:
        deny_terms = {term.casefold() for term in self.config.get("person_deny_terms", [])}
        doc = self.nlp(text)
        results: list[RecognizerResult] = []
        for ent in doc.ents:
            if ent.label_ != "PERSON":
                continue
            tokens = [token.text.strip() for token in ent if token.text.strip()]
            if len(tokens) < 2:
                continue
            if any(token.casefold() in deny_terms for token in tokens):
                continue
            results.append(
                RecognizerResult(
                    entity_type="PERSON",
                    start=ent.start_char,
                    end=ent.end_char,
                    score=0.6,
                )
            )
        return results

    def _dedupe(self, results: list[RecognizerResult], text: str) -> list[RecognizerResult]:
        grouped: dict[tuple[int, int], RecognizerResult] = {}
        best_by_text: dict[tuple[str, str], RecognizerResult] = {}

        for result in sorted(results, key=lambda item: (item.start, item.end, -item.score)):
            snippet = text[result.start : result.end].strip()
            if not snippet:
                continue
            if result.entity_type == "ID_NUMBER" and not any(char.isdigit() for char in snippet):
                continue

            same_span = grouped.get((result.start, result.end))
            if same_span is None or result.score > same_span.score:
                grouped[(result.start, result.end)] = result

        for result in grouped.values():
            snippet = text[result.start : result.end].strip()
            key = (result.entity_type, snippet)
            previous = best_by_text.get(key)
            if previous is None or result.score > previous.score:
                best_by_text[key] = result

        cleaned = sorted(best_by_text.values(), key=lambda item: (item.start, item.end))
        non_overlapping: list[RecognizerResult] = []
        for result in cleaned:
            if not non_overlapping:
                non_overlapping.append(result)
                continue
            last = non_overlapping[-1]
            if result.start < last.end and result.score <= last.score:
                continue
            if result.start < last.end and result.score > last.score:
                non_overlapping[-1] = result
                continue
            non_overlapping.append(result)

        for result in non_overlapping:
            result.analysis_explanation = None
        return non_overlapping
