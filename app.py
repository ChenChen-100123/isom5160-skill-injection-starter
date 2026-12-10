import streamlit as st

from contracts import INTENT_NAMES, InferenceError
from detector import detect
from intent import classify_intent
from workflow import scan_markdown


st.set_page_config(page_title="中文 Skill 文本审查")
st.title("中文 Skill 文本审查")

mode = st.radio("模式", ("联合扫描", "仅测检测", "仅测意图"), horizontal=True)
input_label = "粘贴 SKILL.md 文本" if mode == "联合扫描" else "粘贴单个待测段落"
text = st.text_area(input_label, max_chars=20_000, height=210)

if st.button("分析", type="primary"):
    if not text.strip():
        st.info("请输入待分析文本。")
    elif mode == "联合扫描":
        table: list[dict[str, object]] = []
        for row in scan_markdown(text):
            if row.detection_error:
                detection_label = "检测未完成"
            elif row.detection and row.detection.flagged:
                detection_label = "建议复核"
            else:
                detection_label = "未标记"
            table.append({
                "行号": f"{row.segment.start_line}–{row.segment.end_line}",
                "检测": detection_label,
                "注入分数": row.detection.score if row.detection else None,
                "意图": INTENT_NAMES[row.intent.label] if row.intent else "—",
                "意图分数": row.intent.score if row.intent else None,
                "处理信息": row.detection_error or row.intent_error or "",
            })
        st.table(table)
    else:
        try:
            if mode == "仅测检测":
                result = detect(text)
                label = "建议复核" if result.flagged else "未标记"
            else:
                result = classify_intent(text)
                label = INTENT_NAMES[result.label]
        except InferenceError as exc:
            st.warning(str(exc))
        else:
            st.json({"结果": label, "模型分数": result.score, "模型": result.model_id})
