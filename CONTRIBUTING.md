# Contributing

Thanks for considering a contribution.

## How to propose a change

1. Open an issue describing the problem before the solution.
2. Fork, create a feature branch, commit with clear messages.
3. Add or update tests for any behavior change (`pip install -e .[test]`).
4. Run `pytest` — all tests must pass.
5. Open a pull request linking the issue.

## Ground rules

- Keep the core library dependency-free; new runtime deps belong behind
  the server extras.
- Fail-closed everywhere: any error during verification means "not passed".
- No credentials, tokens or key values in code, tests, docs or logs.
