<!-- mcp-name: io.github.tanbopiao/criterion-kit -->

# criterion-kit（判据工具箱）

[English](README.md) | 简体中文

> 网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）

**开工前先定验收判据，交付时用机器对拍产物，失败后提炼成可复用的回归资产。**

三个核心组件，外加两个接入面（MCP server + REST 门面）：

| 组件 | 作用 |
|---|---|
| `criterion_front` | 任务描述 → 可执行的验收判据集（判据 DSL） |
| `acceptance` | 产物对拍判据（本地文件 / URL / 文本），输出逐条可解释的验收报告 |
| `rework` | 失败归类 + 负向真值提炼，落盘为 JSON |
| `server.mcp_server` | MCP 工具：`build_criteria`、`verify_artifact`、`distill_failure` |
| `server.rest` | REST 门面：`POST /v1/verify`、`POST /v1/failures` —— 真鉴权、审计留痕、免费额度 |

核心原则：**只有落盘或真实抓取到的产物才算完成，口头声称不算。**

## Agent 一键接入

```bash
pip install criterion-kit
claude mcp add criterion-kit -- criterion-kit-mcp
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
- 可跑示例：[examples/](examples/)（MCP 调用 + REST 调用各一个）

## 为什么需要它

AI 智能体最常见的失信是嘴上说「做完了」却拿不出证明。criterion-kit 把尺子
显式化（判据先行）、把检查机械化（只认落盘证据）、把失败变成资产（负向真值）。
REST 门面补上了多数 API 网关跳过的东西：真的会拒绝的鉴权，和逐次调用的审计留痕。

## 快速开始

```python
from criterion_kit import CriterionFront, Acceptance, Artifact

# 1. 先定尺子
cs = CriterionFront().build("compute the sum: 2277", output_path="out.txt")

# 2. 对拍产物
report = Acceptance().check(cs, Artifact(path="out.txt"))
print(report.all_passed)      # 产物真正达标之前是 False
print(report.to_dict())       # 可解释：逐条判据的裁决
```

## MCP server

```bash
pip install criterion-kit
# 以 stdio 方式暴露为 MCP 工具：
criterion-kit-mcp
```

宿主配置：

```json
{"mcpServers": {"criterion-kit": {
  "command": "criterion-kit-mcp"}}}
```

工具：`build_criteria(task, output_path)` → 判据 JSON；
`verify_artifact(criteria_json, artifact_path|artifact_text|artifact_url)` →
裁决报告；`distill_failure(...)` → 负向真值。

## REST 门面

```bash
export CRITERION_KIT_API_KEYS="sk-your-key-1,sk-your-key-2"
export CRITERION_KIT_FREE_QUOTA=20          # 每把钥匙的免费核验次数
uvicorn criterion_kit.server.rest:app --port 8300
```

```bash
curl -X POST localhost:8300/v1/verify \
  -H "Authorization: Bearer sk-your-key-1" \
  -H "Content-Type: application/json" \
  -d '{"task": "compute the sum: 2277", "artifact_text": "sum is 2277"}'
```

响应带溯源信封：`envelope_id`、`created_at`、`payload_sha256`、
`quota_remaining`，以及逐条判据的完整裁决。

### 鉴权（真拒绝，fail-closed）

- 钥匙来自环境变量 `CRITERION_KIT_API_KEYS`（逗号分隔）。
  **未配置任何钥匙 → 一律拒绝。**
- 钥匙缺失或无效返回 HTTP 401。原始钥匙值永远不会出现在响应或日志里——
  只留一段 SHA-256 短指纹。
- 每次调用向审计日志追加一行 JSON（`CRITERION_KIT_AUDIT_LOG`，
  默认 `./criterion_kit_audit.log`）。

### 免费额度

每把钥匙有 `CRITERION_KIT_FREE_QUOTA` 次核验（默认 20）——足够你做第一次
对照实验：同一个任务，判据先行交付 vs 不设判据直接交付。额度用尽返回
HTTP 402 并附升级提示；额度大小可配置。

## 安装

```bash
pip install criterion-kit
```

需要 Python 3.10+。运行时依赖：`mcp`、`fastapi`、`uvicorn`、`pydantic`
（核心库本身零依赖；服务端依赖为可选项，测试用
`pip install criterion-kit[test]`）。

## 状态

v0.2 新增 MCP server、带真鉴权与审计留痕的 REST 门面、免费额度机制。
已知待办：

- LLM 辅助判据综合（沿用同一 `build()` 接口）
- URL 产物抓取加固（重定向、大小限制、内容类型检查）
- 失败模式分类扩展（现有五种内置模式之外）
- 回归套件执行器（当前只输出检查描述，不含执行器）

## 许可证

Apache-2.0

## 链接

项目主页：[huodouai.com](https://huodouai.com)

## 联系

- 邮箱：[195162494@qq.com](mailto:195162494@qq.com)
- 官网：[huodouai.com](https://www.huodouai.com)

## 常见问题

**criterion-kit 是什么？**
criterion-kit 是 tanbopiao 保存网络的自有作品：开工前定验收判据、交付时机器对拍产物、失败后提炼为可复用资产。对齐网络收编标准并持续维护。

**谁在维护这个仓库？**
[tanbopiao 保存网络](https://github.com/tanbopiao)——维护者站点：[huodouai.com](https://huodouai.com)。

**它属于一个更大的网络吗？**
是的。它属于 [tanbopiao 保存网络](https://github.com/tanbopiao)，遵循网络的收编标准；维护者站点见 [huodouai.com](https://huodouai.com)。

<!-- ECOSYSTEM:START -->
---
**生态导航**：本作品属于 [元枢工具货架](https://github.com/tanbopiao)（32 件 MCP，自动聚合）。
同门：[tanze](https://github.com/tanbopiao/tanze)（深研） · [pialuo](https://github.com/tanbopiao/pialuo)（网页提取） · [wengu](https://github.com/tanbopiao/wengu)（跨会话记忆） · [jiwei](https://github.com/tanbopiao/jiwei)（像素特效） · [constraint-runtime](https://github.com/tanbopiao/constraint-runtime)（约束治理） · [agent-eval-engine](https://github.com/tanbopiao/agent-eval-engine)（可验证评测） · [全部作品](https://github.com/tanbopiao)
<!-- ECOSYSTEM:END -->
