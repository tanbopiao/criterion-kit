---
name: criterion-kit
description: 当用户需要给任务先定验收标准、核验交付物是否真的完成、或把失败教训沉淀成可复用经验时使用。适用于 AI 产出验收、任务完成度核查、回归复盘等场景：先定判据、再机械验收、失败回炉，只认落盘证据，不认口头承诺。
---

# 判据封装 criterion-kit

核心理念：**先定判据（criteria first）、机械验收（on-disk evidence only）、失败回炉（negative truths）**。
只有落盘的文件或实际取回的内容才算完成，口头声明不算。

## 什么时候用

- 用户交代一项任务，希望"做完"有客观标准，而不是凭感觉说完成。
- 需要核验一份交付物（本地文件、URL、文本）是否满足事先约定的要求。
- 任务失败后，希望把失败原因沉淀成可复用的"负面事实"，避免重复踩坑。

## 工作流（三步）

1. **判据前置**：动手前先把任务描述转成可执行的验收标准集（criteria DSL）。
2. **产物验收**：交付物对照判据逐条机械核验，输出可解释的逐条结论报告。
3. **失败回炉**：验收不通过时，对失败分类并蒸馏出负面事实，持久化为 JSON，供后续回归。

## 安装与调用

```bash
pip install criterion-kit
```

Python 调用：

```python
from criterion_kit import CriterionFront, Acceptance, Artifact

# 1. 先定尺子
cs = CriterionFront().build("compute the sum: 2277", output_path="out.txt")

# 2. 核验交付物
report = Acceptance().check(cs, Artifact(path="out.txt"))
print(report.all_passed)   # 全部通过前为 False
print(report.to_dict())    # 逐条可解释结论
```

MCP 方式（供支持 MCP 的智能体使用）：

```json
{"mcpServers": {"criterion-kit": {"command": "criterion-kit-mcp"}}}
```

工具：`build_criteria(task, output_path)` 生成判据；`verify_artifact(criteria_json, artifact_path|artifact_text|artifact_url)` 输出裁决报告；`distill_failure(...)` 蒸馏负面事实。

REST 门面（自建服务时使用）：

```bash
export CRITERION_KIT_API_KEYS="sk-your-key-1,sk-your-key-2"
export CRITERION_KIT_FREE_QUOTA=20
uvicorn criterion_kit.server.rest:app --port 8300
```

```bash
curl -X POST localhost:8300/v1/verify \
  -H "Authorization: Bearer sk-your-key-1" \
  -H "Content-Type: application/json" \
  -d '{"task": "compute the sum: 2277", "artifact_text": "sum is 2277"}'
```

响应带溯源信封：`envelope_id`、`created_at`、`payload_sha256`、`quota_remaining` 与逐条裁决。

## 使用要点

- 判据要写得可机械判定：路径、数值、格式、必含内容，避免"看起来不错"这类主观表述。
- 验收只认证据：本地文件、可取回的 URL、或直接给到的文本；对话里的转述不作为完成依据。
- 失败不是终点：每次不通过都应蒸馏负面事实并归档，形成可回归的资产。

## 来源

- 开源仓库：https://github.com/tanbopiao/criterion-kit
- PyPI：https://pypi.org/project/criterion-kit/
- 提供方：火斗云智AIOS · 元极恒一
