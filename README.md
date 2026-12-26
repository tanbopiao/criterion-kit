<!-- mcp-name: io.github.tanbopiao/criterion-kit -->

# criterion-kit

[![PyPI](https://img.shields.io/pypi/v/criterion-kit.svg)](https://pypi.org/project/criterion-kit/)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![MCP Registry](https://img.shields.io/badge/MCP_Registry-io.github.tanbopiao%2Fcriterion--kit-blue)](https://registry.modelcontextprotocol.io/)
[![MCP server](https://glama.ai/mcp/servers/tanbopiao/criterion-kit/badges/score.svg)](https://glama.ai/mcp/servers/tanbopiao/criterion-kit)

English | [简体中文](README.zh.md)

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
Define acceptance criteria **before** work starts, verify deliverables **mechanically**, and distill every failure into a reusable regression asset.

Three components, now with two integration surfaces (MCP server + REST facade):

| Component | What it does |
|---|---|
| `criterion_front` | Task description → executable acceptance-criteria set (criteria DSL) |
| `acceptance` | Artifact-vs-criteria verification (local file / URL / text) with explainable reports |
| `rework` | Failure classification + negative-truth distillation, persisted as JSON |
| `server.mcp_server` | MCP tools: `build_criteria`, `verify_artifact`, `distill_failure` |
| `server.rest` | REST facade: `POST /v1/verify`, `POST /v1/failures` — real API-key auth, audit log, free quota |

Core principle: only on-disk or fetched artifacts count as done. Verbal claims do not.

## Agent 一键接入

```bash
pip install criterion-kit
claude mcp add criterion-kit -- criterion-kit-mcp
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
- Runnable examples: [examples/](examples/) (one MCP call + one REST call)

## Why

AI agents claim "done" without proof. criterion-kit makes the ruler explicit
(criteria first), the check mechanical (on-disk evidence only), and every
failure reusable (negative truths). The REST facade adds what most API
gateways skip: authentication that actually rejects, and a per-call audit
trail.

## Quick start

```python
from criterion_kit import CriterionFront, Acceptance, Artifact

# 1. Set the ruler first
cs = CriterionFront().build("compute the sum: 2277", output_path="out.txt")

# 2. Verify the deliverable against it
report = Acceptance().check(cs, Artifact(path="out.txt"))
print(report.all_passed)      # False until the artifact really checks out
print(report.to_dict())       # explainable: per-criterion verdicts
```

## MCP server

```bash
pip install criterion-kit
# expose as MCP tools (stdio):
criterion-kit-mcp
```

Host config:

```json
{"mcpServers": {"criterion-kit": {
  "command": "criterion-kit-mcp"}}}
```

Tools: `build_criteria(task, output_path)` → criteria JSON;
`verify_artifact(criteria_json, artifact_path|artifact_text|artifact_url)` →
verdict report; `distill_failure(...)` → negative truth.

## REST facade

```bash
export CRITERION_KIT_API_KEYS="sk-your-key-1,sk-your-key-2"
export CRITERION_KIT_FREE_QUOTA=20          # free verifications per key
uvicorn criterion_kit.server.rest:app --port 8300
```

```bash
curl -X POST localhost:8300/v1/verify \
  -H "Authorization: Bearer sk-your-key-1" \
  -H "Content-Type: application/json" \
  -d '{"task": "compute the sum: 2277", "artifact_text": "sum is 2277"}'
```

Response carries a provenance envelope: `envelope_id`, `created_at`,
`payload_sha256`, `quota_remaining`, and the full per-criterion verdict.

### Authentication (real, fail-closed)

- Keys come from the `CRITERION_KIT_API_KEYS` environment variable
  (comma-separated). **No keys configured → every request is rejected.**
- Invalid or missing keys get HTTP 401. The raw key value never appears in
  responses or logs — only a short SHA-256 fingerprint.
- Every call appends one JSON line to the audit log
  (`CRITERION_KIT_AUDIT_LOG`, default `./criterion_kit_audit.log`).

### Free quota

Each key gets `CRITERION_KIT_FREE_QUOTA` verifications (default 20) — enough
to run your first side-by-side comparison: the same task delivered with
criteria-first discipline vs without. Exhausted quota returns HTTP 402 with
an upgrade hint; quota size is configurable.

## Install

```bash
pip install criterion-kit
```

Requires Python 3.10+. Runtime deps: `mcp`, `fastapi`, `uvicorn`, `pydantic`
(the core library itself stays dependency-free; server extras are opt-in via
`pip install criterion-kit[test]` for tests).

## Status

v0.2 adds the MCP server, the REST facade with real auth + audit logging,
and the free-quota mechanism. Known TODOs:

- LLM-assisted criterion synthesis (behind the same `build()` interface)
- URL artifact fetching hardening (redirects, size limits, content-type checks)
- Failure-mode taxonomy expansion beyond the five built-in modes
- Regression suite runner (currently emits check descriptions, not an executor)

## License

Apache-2.0

## Links

Project home: [huodouai.com](https://huodouai.com)


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is criterion-kit?**
criterion-kit (criterion-kit) — Define acceptance criteria before work starts, verify deliverables mechanically, and distill every failure into a reusab. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

<!-- ECOSYSTEM:START -->
---
**生态导航**：本作品属于 [元枢工具货架](https://github.com/tanbopiao)（32 件 MCP，自动聚合）。
同门：[tanze](https://github.com/tanbopiao/tanze)（深研） · [pialuo](https://github.com/tanbopiao/pialuo)（网页提取） · [wengu](https://github.com/tanbopiao/wengu)（跨会话记忆） · [jiwei](https://github.com/tanbopiao/jiwei)（像素特效） · [constraint-runtime](https://github.com/tanbopiao/constraint-runtime)（约束治理） · [agent-eval-engine](https://github.com/tanbopiao/agent-eval-engine)（可验证评测） · [全部作品](https://github.com/tanbopiao)
<!-- ECOSYSTEM:END -->
