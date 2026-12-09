# Project boundaries

This public repository owns independently specified research experiments and synthetic examples.
Keep conversation text, screenshots, identities, source mappings, private research implementations,
market datasets, credentials and generated results outside every checkout. Do not import another
private repository or publish its code, parameter sets or results as part of this project.

Use explicit external input and output paths. Never attach to messaging clients or acquire keys.
Public CI runs synthetic data only, uses standard GitHub-hosted runners and no private credentials.
Research proxies do not establish executable account performance. Preserve failed and missing cases.
Freeze hypotheses before experiments and retain negative outcomes outside Git.

Validate with `uv run --locked ruff check .`, `uv run --locked ruff format --check .`,
and `uv run --locked python -m unittest discover -s tests -v`.
Use synthetic CLI integration tests for the end-to-end entry point.
English documents are authoritative; keep their zh-CN companions aligned.
