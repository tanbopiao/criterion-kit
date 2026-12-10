# Security Policy

## Reporting a Vulnerability

Report security issues by opening a private security advisory on GitHub
(Repository → Security → Advisories → New draft security advisory).

Please do not open public issues for security vulnerabilities.

## Scope

- The REST facade (`criterion_kit.server.rest`) handles authentication and
  audit logging; report any bypass, key leakage or log-forgery issue.
- The MCP server (`criterion_kit.server.mcp_server`) runs locally with the
  host's privileges; report anything that reads files beyond the requested
  artifact paths.

## Supported Versions

| Version | Supported |
|---------|-----------|
| 0.2.x   | yes       |
| 0.1.x   | best-effort |
