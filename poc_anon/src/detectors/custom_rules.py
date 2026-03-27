from __future__ import annotations

from presidio_analyzer import Pattern, PatternRecognizer


def build_pattern_recognizers(config: dict) -> list[PatternRecognizer]:
    recognizers: list[PatternRecognizer] = []
    for entity_type, expressions in config["patterns"].items():
        patterns = [
            Pattern(name=f"{entity_type.lower()}_{index}", regex=expression, score=0.7)
            for index, expression in enumerate(expressions, start=1)
        ]
        recognizers.append(PatternRecognizer(supported_entity=entity_type, patterns=patterns))
    return recognizers
