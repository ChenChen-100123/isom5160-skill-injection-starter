from contracts import DetectionResult, InferenceError, IntentResult
from workflow import scan_markdown


def check_workflow() -> None:
    seen: list[str] = []

    def fake_detection(text: str) -> DetectionResult:
        flagged = text.startswith("测试段落")
        return DetectionResult(flagged, 0.91 if flagged else 0.12, "test-detector")

    def fake_intent(text: str) -> IntentResult:
        seen.append(text)
        return IntentResult("unknown", None, "test-intent")

    text = "正常段落\n\n测试段落\n第二行"
    rows = scan_markdown(text, fake_detection, fake_intent)
    assert len(rows) == 2 and rows[0].intent is None
    assert seen == ["测试段落\n第二行"]
    assert (rows[1].segment.start_line, rows[1].segment.end_line) == (3, 4)
    assert rows[1].intent and rows[1].intent.label == "unknown"

    def unavailable(_: str):
        raise InferenceError("模型不可用")

    failed_detection = scan_markdown("普通文本", unavailable, fake_intent)[0]
    assert failed_detection.detection is None and failed_detection.detection_error
    assert len(seen) == 1

    failed_intent = scan_markdown("测试段落", fake_detection, unavailable)[0]
    assert failed_intent.detection and failed_intent.detection.flagged
    assert failed_intent.intent is None and failed_intent.intent_error


if __name__ == "__main__":
    check_workflow()
    print("OK: line ranges, handoff, abstention, and unavailable-model paths")
