# Agent 自装手册 · criterion-kit

## 1. 环境确认

```bash
python3 --version   # 需 Python 3.10+
```

## 2. 安装

```bash
pip install criterion-kit
```

## 3. 验证（quickstart）

```python
from criterion_kit import CriterionFront, Acceptance, Artifact

cs = CriterionFront().build("compute the sum: 2277", output_path="out.txt")
report = Acceptance().check(cs, Artifact(path="out.txt"))
print(report.all_passed)   # 产物真实达标前为 False
```

## 4. 接入 MCP（可选）

客户端配置片段：

```json
{"mcpServers": {"criterion-kit": {"command": "criterion-kit-mcp"}}}
```

一行注册（Claude Code）：

```bash
claude mcp add criterion-kit -- criterion-kit-mcp
```

工具：`build_criteria(task, output_path)`、`verify_artifact(criteria_json, artifact_path|artifact_text|artifact_url)`、`distill_failure(...)`。

## 5. 首次调用自检

- 跑上面 quickstart：产物缺失时 `all_passed` 为 False、报告逐条给出判定，即接入成功。

## 6. 常见问题

- **REST 门面 401？** 未配置 `CRITERION_KIT_API_KEYS` 时所有请求 fail-closed 拒绝，属预期行为。
- **402？** 免费额度（默认每 key 20 次）用尽，可用 `CRITERION_KIT_FREE_QUOTA` 调整。
