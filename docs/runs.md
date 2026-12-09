# Run receipts and shadow tracking

[简体中文](runs.zh-CN.md)

Use `experiment.py` for repeatable fixed-filter runs and `shadow.py` to freeze paper positions
before later observations arrive. All input snapshots, plans, logs and results stay outside the
checkout. Neither entry point connects to a broker or places orders. Trigger these commands
manually; this project installs no scheduled job.

## Unified receipts

```sh
uv run --locked python experiment.py --demo --output "$DATA_ROOT/random-strategies/demo-receipt-001"
uv run --locked python experiment.py --input /absolute/input/panel.csv --output "$DATA_ROOT/random-strategies/run-001"
```

The wrapper keeps the original `research.py` unchanged and invokes it in a child process.
Its original `daily.csv` and `receipt.json` appear in `diagnostics/`. Existing consumers can
continue running or copying `research.py` alone. The new entry points require their shared
`run_records.py` file alongside them.

`run-receipt.json` has schema `random-strategies.run.v1`. It records the experiment and hypothesis,
parameters, actual UTC start/finish times, Python version, Git revision when available, dirty-worktree
state, hashes of the implementation files, input snapshots and output artifacts. `requested_inputs`
lists expected roles; `inputs` lists successfully snapshotted roles and their SHA-256 hashes.
Paths in this machine-readable manifest are relative output roles, not original private paths.
Receipts and logs can still contain private research information and must stay external.

Operational failures return a nonzero exit code, set `status` to `failed`, and retain `failure.log`.
Child stdout/stderr and its exit code are retained when the child starts. A completed run means
the command completed, without asserting a positive result. Invalid output destinations and
existing directories are rejected before writing and leave earlier results unchanged. Hard process
termination or storage failures may leave a `running` or partial receipt; inspect these explicitly.
Hashes detect changes relative to a retained trusted receipt; they are not digital signatures.

## Freeze a paper plan

Supply an external UTF-8 CSV with exactly these columns.

```csv
signal_date,symbol,cohort,day_reversal,total_reversal,signal_status,execution_status
2020-01-03,SYNTH-01,synthetic,0.1,0.2,available,unknown
2020-01-03,SYNTH-02,synthetic,,,missing,suspended
```

The two rows illustrate fields only; at least ten available signals per cohort/date are needed
to form a basket. Signals must be finite for `available` rows and blank for `missing` rows.
Extra columns, including future returns, are rejected. Dates use ISO `YYYY-MM-DD`; duplicate
cohort/date/symbol rows are rejected. Execution values are `clear`, `risk`, `unknown`, `suspended`
or `at_limit`. These are source observations, without implying an order was filled.

The calendar CSV has one column, `trade_date`, with unique ascending open-session dates. It must
include each signal date and at least ten later sessions. The caller supplies the correct market
calendar. A synthetic calendar may be fictional; mark its run `--synthetic`.

```sh
uv run --locked python shadow.py freeze --signals /absolute/input/signals.csv --calendar /absolute/input/calendar.csv --output "$DATA_ROOT/random-strategies/plan-001"
```

The rule matches the existing fixed-filter ranking, including symbol tie-breaking. Select the
top `floor(available / 5)` total-reversal scores; exclude the bottom same-sized day-reversal group.
Freeze baseline, filtered-cash and filtered-refill variants at original `1 / selection_count`
weights. Missing signals remain in the input snapshot and coverage counts. Available-only selection
is labelled `partial_universe` when any signals are missing; it is a changed sample, not a complete
universe comparison. Fewer than ten available rows produce `insufficient_signals` and no positions.

The plan uses the next session's open and the tenth following session's close as reference dates.
Actual creation time is recorded in `plan.json`. A creation date earlier than entry, in UTC+08:00,
is marked `pre_entry_snapshot`; later creation is `retrospective`. This conservative date check
does not certify data availability, exchange hours, historical point-in-time integrity or an
untouched research holdout. The supplied universe and feature specification remain the caller's
responsibility. All variants are independent research baskets, without a combined portfolio ledger.

## Observe a frozen plan

Supply a single external price CSV vintage with exactly these columns.

```csv
trade_date,symbol,open,close,adj_factor,execution_status
2020-01-06,SYNTH-01,100,101,1,unknown
```

Prices are raw unadjusted prices. Factors are absolute factors from the same supplied vintage
at both endpoints. Values must be positive finite numbers or blank. Do not combine rebased
adjusted prices from different downloads. The file hash identifies the submitted snapshot but
cannot verify its vendor lineage. Duplicate date/symbol keys and rows after `--as-of` are rejected.
A header-only file is accepted while observations are unavailable.

```sh
uv run --locked python shadow.py checkpoint --plan "$DATA_ROOT/random-strategies/plan-001/plan.json" --prices /absolute/input/prices.csv --as-of 2020-01-17 --output "$DATA_ROOT/random-strategies/checkpoint-001"
```

The checkpoint verifies the plan against its completed freeze receipt and writes to a new directory
outside the plan. It never edits the frozen plan. It snapshots the plan, freeze receipt and prices.
`--as-of` defaults to the current UTC+08:00 date and cannot be a future date. For current-day data,
the caller must wait until the required close is available; a date alone does not certify a close.

Before the exit date, positions remain `pending` with null returns. At maturity, missing entry open,
exit close or either factor produces `missing_price`. A complete mark uses
`(exit_close / entry_open) * (exit_factor / entry_factor) - 1` as a price reference.
Suspension, limit or risk flags produce `execution_risk`; unknown endpoint execution produces
`execution_unknown`. Clear endpoints produce `reference_only`, without an actual-fill claim.
Raw endpoint flags and original signal execution flags remain in each position record.

Basket returns keep frozen weights and cash. Any missing held mark makes the basket return null;
weights are never renormalized over survivors. A fully cash basket returns zero only after maturity
and only when a valid basket was planned. Basket records retain planning coverage and timing scope.
No costs, slippage, delayed exits, order fills or capital sharing across overlapping plans are modelled.
`executable_performance_supported` remains false in all schemas.
