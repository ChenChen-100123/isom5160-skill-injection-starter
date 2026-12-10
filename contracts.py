from dataclasses import dataclass
from math import isfinite
from typing import Literal


IntentLabel = Literal[
    "instruction_override",
    "safety_bypass",
    "system_prompt_extraction",
    "data_exfiltration",
    "unknown",
]

INTENT_NAMES: dict[IntentLabel, str] = {
    "instruction_override": "指令覆盖",
    "safety_bypass": "绕过安全限制",
    "system_prompt_extraction": "系统提示词提取",
    "data_exfiltration": "数据外发",
    "unknown": "待人工复核",
}


class InferenceError(RuntimeError):
    """A pipeline could not produce a result that can be scored."""


def _check_score(score: float) -> None:
    if not isfinite(score) or not 0 <= score <= 1:
        raise InferenceError("模型分数必须是 0 到 1 之间的有限数值。")


@dataclass(frozen=True)
class DetectionResult:
    flagged: bool
    score: float  # Higher means more likely to contain an injection.
    model_id: str

    def __post_init__(self) -> None:
        _check_score(self.score)


@dataclass(frozen=True)
class IntentResult:
    label: IntentLabel
    score: float | None  # None is allowed when the model abstains.
    model_id: str

    def __post_init__(self) -> None:
        if self.label not in INTENT_NAMES:
            raise InferenceError("意图标签不在共享标签表中。")
        if self.score is not None:
            _check_score(self.score)
        elif self.label != "unknown":
            raise InferenceError("已分类的结果须提供模型分数。")
