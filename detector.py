from contracts import DetectionResult, InferenceError


def detect(text: str) -> DetectionResult:
    """Return the injection score and decision for one plain-text segment."""
    # Pipeline 1 owner: load and cache your Hugging Face classifier here.
    # Map its output to an injection score and apply your validation threshold.
    raise InferenceError("Pipeline 1 尚未接入检测模型。")
