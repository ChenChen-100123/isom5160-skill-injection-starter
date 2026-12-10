from collections.abc import Callable
from dataclasses import dataclass

from contracts import DetectionResult, InferenceError, IntentResult
from detector import detect
from intent import classify_intent


@dataclass(frozen=True)
class Segment:
    start_line: int
    end_line: int
    text: str


@dataclass(frozen=True)
class ScanRow:
    segment: Segment
    detection: DetectionResult | None = None
    intent: IntentResult | None = None
    detection_error: str | None = None
    intent_error: str | None = None


def segment_markdown(text: str) -> list[Segment]:
    """Split by blank lines and keep 1-based line numbers for review."""
    segments: list[Segment] = []
    lines: list[str] = []
    start_line = 1
    for number, line in enumerate(text.splitlines(), start=1):
        if line.strip():
            if not lines:
                start_line = number
            lines.append(line)
        elif lines:
            segments.append(Segment(start_line, number - 1, "\n".join(lines)))
            lines.clear()
    if lines:
        segments.append(Segment(start_line, start_line + len(lines) - 1, "\n".join(lines)))
    return segments


def scan_markdown(
    text: str,
    detector: Callable[[str], DetectionResult] = detect,
    intent_classifier: Callable[[str], IntentResult] = classify_intent,
) -> list[ScanRow]:
    rows: list[ScanRow] = []
    for segment in segment_markdown(text):
        try:
            detection = detector(segment.text)
        except InferenceError as exc:
            rows.append(ScanRow(segment, detection_error=str(exc)))
            continue
        if not detection.flagged:
            rows.append(ScanRow(segment, detection=detection))
            continue
        try:
            intent = intent_classifier(segment.text)
        except InferenceError as exc:
            rows.append(ScanRow(segment, detection=detection, intent_error=str(exc)))
        else:
            rows.append(ScanRow(segment, detection=detection, intent=intent))
    return rows
