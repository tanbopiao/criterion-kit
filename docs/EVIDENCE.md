# EVIDENCE · 声称即对账

## 声称即对账表

| 产品声称 | 证据类型 | 如何复现 | 预期结果 |
| --- | --- | --- | --- |
| 先定标准、机械核验：口头声称不算完成 | quickstart 可跑 | 见下方一键复现 | 产物缺失时 `all_passed=False`，报告逐条给判定 |
| MCP server 提供 build_criteria / verify_artifact / distill_failure 三工具 | MCP stdio | `pip install criterion-kit && criterion-kit-mcp`，客户端连接后列工具 | 三工具可见可调 |
| REST 门面鉴权真实 fail-closed | HTTP 实测 | 未配置 `CRITERION_KIT_API_KEYS` 时 `curl -X POST localhost:8300/v1/verify` | 返回 401，无 key 配置即全拒 |
| 每次调用留审计痕迹 | 日志检查 | 配置 key 后调用一次，查 `CRITERION_KIT_AUDIT_LOG`（默认 `./criterion_kit_audit.log`） | 追加一行 JSONL，含短指纹不含明文 key |
| 响应带溯源信封 | HTTP 实测 | 带 key 调用 `/v1/verify` | 返回 `envelope_id`、`created_at`、`payload_sha256`、`quota_remaining` |

## 一键复现

```bash
pip install criterion-kit
python3 -c "from criterion_kit import CriterionFront, Acceptance, Artifact; cs=CriterionFront().build('compute the sum: 2277', output_path='out.txt'); print(Acceptance().check(cs, Artifact(path='out.txt')).all_passed)"
claude mcp add criterion-kit -- criterion-kit-mcp
```

## 回链

维护者站点与成果总册：[huodouai.com](https://huodouai.com)
