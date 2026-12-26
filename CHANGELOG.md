# Changelog

All notable changes to criterion-kit are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/); versioning follows
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- **Embodied examples** (`examples/embodied/`): three software-simulated
  scenarios -- grasp (displacement threshold, grip-force hard limit, drop
  evidence), navigation (arrival radius, collision-free rule, time budget)
  and manipulation (completion degree, process safety, end state). Each runs
  on plain JSON sensor logs, no robot or simulator required; connect a real
  robot by swapping the JSON data source.
- `examples/README.md`: index of runnable examples with a bilingual note on
  the embodied examples.

## [0.2.0] - 2026-12-10

### Added

- **MCP server** (`criterion-kit-mcp`): exposes `build_criteria`,
  `verify_artifact` and `distill_failure` as MCP tools over stdio; published
  to the official MCP Registry as `io.github.tanbopiao/criterion-kit`.
- **REST facade** (`criterion_kit.server.rest`): `POST /v1/verify` and
  `POST /v1/failures` behind a FastAPI app, with a provenance envelope
  (`envelope_id`, `created_at`, `payload_sha256`, `quota_remaining`) on every
  response.
- **Real authentication, fail-closed**: API keys via `CRITERION_KIT_API_KEYS`;
  no keys configured means every request is rejected; raw key values never
  appear in responses or logs (SHA-256 fingerprint only).
- **Audit log**: every call appends one JSON line
  (`CRITERION_KIT_AUDIT_LOG`, default `./criterion_kit_audit.log`).
- **Free quota**: per-key verification quota via `CRITERION_KIT_FREE_QUOTA`
  (default 20); exhausted quota returns HTTP 402 with an upgrade hint.

## [0.1.0] - 2026-12

### Added

- **`criterion_front`**: task description → executable acceptance-criteria set
  (criteria DSL).
- **`acceptance`**: artifact-vs-criteria verification (local file / URL /
  text) with explainable per-criterion reports.
- **`rework`**: failure classification + negative-truth distillation,
  persisted as JSON.
- Core library ships with zero runtime dependencies; server extras (`mcp`,
  `fastapi`, `uvicorn`, `pydantic`) are opt-in.
- Published to PyPI as [`criterion-kit`](https://pypi.org/project/criterion-kit/).
