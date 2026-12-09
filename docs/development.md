# Development and CI

[简体中文](development.zh-CN.md)

```sh
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python -m unittest discover -s tests -v
git diff --check
```

Runtime uses the Python standard library; Ruff is the sole locked development dependency.
No type checker, coverage gate or separate dependency-audit job is configured yet.
Tests cover missing-component handling, cash weights, refill behavior, input validation,
execution-status preservation and a subprocess CLI demo. All fixtures are synthetic.

CI runs tests on standard Linux and Windows GitHub-hosted runners with Python 3.11 and 3.13.
The Linux lint job installs the locked development environment. Workflows have read-only repository
permissions, bounded timeouts, cancellation of superseded runs and no secrets or uploaded artifacts.
No private market research runs automatically. A green CI run validates code and the synthetic
contract, not a market hypothesis or consumer adoption.

Repository visibility, merges, release publication, deployment and external adoption are separate
states. Report only those confirmed by actual remote evidence.
