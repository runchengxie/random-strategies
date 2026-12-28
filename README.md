# Random Strategies

[简体中文](README.zh-CN.md)

Independent quantitative research experiments, with reproducible synthetic examples.
Ideas may start in conversations, papers or observations. Each experiment defines its own
hypothesis and records its assumptions before examining results.

Use this repository to share independently specified methods, test fixtures and public evidence. Keep the full study history with its research owner, including ideas still under review and rejected variants. See the [publication boundary](docs/research.md).

Browse the [research catalog](https://runchengxie.github.io/random-strategies/) or its
[source entries](catalog/README.md). Each entry shows its question, public evidence stage
and next evidence requirement.

## Run the demo

Install Python 3.11+ and [uv](https://docs.astral.sh/uv/), then run:

```sh
uv sync --locked
uv run --locked python research.py --demo --output "$DATA_ROOT/random-strategies/demo-001"
```

Set `DATA_ROOT` to an absolute directory outside the checkout. The command creates a new
output directory containing `daily.csv` and `receipt.json`. It refuses to overwrite results.
The demo uses fictional securities and generated returns.

## Current experiment

The fixed-filter experiment compares a top-quintile total-reversal basket with two variants
that exclude the highest past intraday-return quintile. One variant holds removed weights
in cash; the other refills the basket to the original position count. It preserves missing
prices and execution-risk counts. Outputs are price-reference diagnostics, not account returns.

Use your own external CSV with `--input` instead of `--demo`.
[Input and output contracts](docs/contracts.md) describe the required fields.
[Research workflow](docs/research.md) explains evidence, privacy and experiment records.
[Experiment index](docs/experiments/index.md) lists protocols, evidence stages and open questions.
[Development and CI](docs/development.md) lists validation commands and limits.

[Run receipts and shadow tracking](docs/runs.md) describes input snapshots, frozen paper plans
and later reference-price checkpoints.

Raw conversations, source identities, images, private market data and real research results
stay outside this repository. Public CI runs synthetic examples only. No messaging-client
connection, key acquisition, broker connection or order execution is included.
