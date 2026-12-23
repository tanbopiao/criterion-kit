# AGENTS.md · 给智能体的仓库说明

criterion-kit：先定验收标准、再机械核验产物、失败沉淀为回归资产。三个核心组件（criterion_front / acceptance / rework）＋两个接入面（MCP server / REST facade）。

## 结构

- `criterion_kit/`：核心库（标准先建、产物核验、失败蒸馏）；
- `criterion_kit/server/mcp_server.py`：MCP 工具（build_criteria / verify_artifact / distill_failure）；
- `criterion_kit/server/rest.py`：REST 门面（真实 API-key 鉴权、审计日志、免费额度）；
- `docs/agent-setup.md`：Agent 自装手册；`docs/EVIDENCE.md`：声称即对账。

## 给智能体的约定

- 「完成」只认落盘产物或可拉取产物：口头声称不通过 `verify_artifact` 一律不算数；
- 判分只依据 criteria DSL 的机械判定，不引入模型主观打分；
- 失败必须走 `distill_failure` 沉淀为负真值，供回归复用；
- REST 模式下 API key 只从环境变量 `CRITERION_KIT_API_KEYS` 读取，不写入任何文件或日志。
