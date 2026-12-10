# 中文 Skill 注入检测 · 双 Pipeline 骨架

这个骨架统一了两个模型的接口，并提供一个可以分别调试、最终一起发布的 Streamlit 页面。两条模型适配器都等组员接入各自模型。默认提示“尚未接入”，不会用示例分数冒充模型结果。

## 分工和接口

| 所有者 | 文件 | 接口 | 返回值 |
| --- | --- | --- | --- |
| 检测负责人 | `detector.py` | `detect(text: str) -> DetectionResult` | `flagged`、`score`、`model_id` |
| 意图负责人 | `intent.py` | `classify_intent(text: str) -> IntentResult` | `label`、`score`、`model_id` |
| 两人共同维护 | `contracts.py` | 共享返回类型和意图标签 | 修改前先在 PR 中确认 |
| 集成负责人 | `workflow.py`、`app.py` | 切段、路由、展示 | 同一个 App 调用两条 pipeline |

两边都接收同一个 UTF-8 纯文本段落。`workflow.py` 从空行切段，保留段落行号。在联合扫描中，只有检测器标记的段落会交给意图模型。意图模型只接收原始文本，不依赖检测器的模型、分数或输出格式，所以可以用人工标注的正例独立开发和评估。

- **检测器**把模型输出统一成注入分数（0 到 1，越高越可疑）。在验证集选择阈值，并在适配器内据此设置 `flagged`。`flagged=False` 表示当前模型未标记此段落。
- **意图分类器**返回一个主要意图。共享标签暂对应 #953 的四类：`instruction_override`、`safety_bypass`、`system_prompt_extraction`、`data_exfiltration`。类别最终以数据审核为准。类别不明、当前版本缺少该类别训练数据或分数低于复核阈值时，可返回 `unknown`。这个分数不能与检测分数互换。
- **错误处理**：模型无法加载、接口失败或文本超过模型可接受长度时，适配器应抛出 `InferenceError`。检查 tokenizer 长度并确保输入没有被悄悄截断。联合扫描会把失败段落显示为未完成，或保留可疑判定并显示意图未完成。
- **部署**：每个适配器负责按需加载和缓存自己的 Hugging Face pipeline。正式提交前把共同确认的依赖版本写入 `requirements.txt`，记录模型仓库 ID 和 revision，确保微调、实验和线上使用的是同一份权重。需要访问令牌时用部署平台 Secrets，别提交到 Git。

## 本地启动和协作

Python 3.11 或更新版本。在本目录执行：

```bash
python smoke_test.py
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

先由一人在项目私有 GitHub 仓库提交这个骨架。检测负责人从同一提交创建 `feat/detection`，意图负责人创建 `feat/intent`。各自只修改对应适配器和自己的训练、评测代码。共同文件或新增依赖先在 PR 里对齐。合并后跑一次 `python smoke_test.py`，再用两套真实权重检查“仅测检测”“仅测意图”“联合扫描”，最后从同一 GitHub 仓库的 `main` 部署一个 Streamlit App。

## 数据与联调验收

- 两人共用样本 ID 和不可改动的测试集清单。建议字段：`id, skill_id, family_id, start_line, end_line, language, text, is_injection, intent_label, source`。`intent_label` 仅对已确认的注入正例填写；同一 Skill、模板及其不同语言版本按 `family_id` 分组，避免跨训练和测试。
- 独立评估时，检测模型读全部样本，意图模型读真实阳性的样本。两条 pipeline 分别在各自同一份测试集比较候选并记录准确率和耗时。联合评估另记检测阶段漏报、分类阶段误分、弃答和推理失败。
- 与 SkillSpector 做对照时，输入对齐在同一份中文 Skill，固定 SkillSpector 版本、后端模型和判断口径，比较 `--no-llm`、规则加 LLM 和本项目。段落结果汇总为文件判定。提前记录正常样本误报率、注入召回率和耗时；检测未完成的样本单独计数。基准数据只读文本，不安装或运行 Skill。
- 数据优先核实 Hugging Face 上 SkillTrustBench 的 `SKILL.md` 正文、风险所在位置及中文细类数量；`zh-ipi-bench` 可作为其他文档场景的补充。弱相关的文件级标签不直接用作段落级真值。

## 可以发给队友的说明

> 我先把合并用的骨架搭好了。你从同一个初始提交开 `feat/detection`，接入 `detector.py` 的 `detect(text)`，返回是否可疑、0–1 注入分数和模型 ID。我在 `feat/intent` 实现 `classify_intent(text)`。两边都用同一个文本段落和共享接口，模型各自独立评测；合并后由同一个 Streamlit App 把可疑段落交给意图模型。要改输入输出字段、标签或公共依赖时，先在 PR 里对齐一下。
