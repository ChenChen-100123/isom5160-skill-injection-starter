from contracts import InferenceError, IntentResult


def classify_intent(text: str) -> IntentResult:
    """Return the primary intent for a suspected injection segment."""
    # Pipeline 2 owner: load and cache your Hugging Face classifier here.
    # Map its output to the shared labels; use unknown for an abstention.
    raise InferenceError("Pipeline 2 尚未接入意图分类模型。")
