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
If the system temporary directory is unavailable, set `TMPDIR` to a writable directory
outside the checkout before running tests. The CLI keeps its external-output check enabled.

CI runs tests and the default catalog build on standard Linux and Windows GitHub-hosted runners
with Python 3.11 and 3.13. The Linux lint job installs the locked development environment.
CI has read-only repository permissions, bounded timeouts, cancellation of superseded runs and no
secrets or uploaded artifacts. The separate [Pages workflow](catalog.md) uploads only the built
public site and gives its deploy job scoped publishing permissions.
No private market research runs automatically. A green CI run validates code and the synthetic
contract, not a market hypothesis or consumer adoption.

Repository visibility, merges, release publication, deployment and external adoption are separate
states. Report only those confirmed by actual remote evidence.
