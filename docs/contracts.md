# Fixed-filter contract

[简体中文](contracts.zh-CN.md)

The CSV contains one row per cohort, signal date and security, with no duplicate keys.
Each cohort/date needs at least ten observations. Signals must use information available
after the signal-date close. Universe membership must not depend on forward returns.

| Field | Meaning |
|---|---|
| `signal_date` | ISO date, `YYYY-MM-DD` |
| `symbol` | Nonempty stable identifier |
| `cohort` | Nonempty independent sample label |
| `day_reversal` | Negative sum of five past intraday log returns |
| `total_reversal` | Negative past five-session close-to-close log return |
| `forward_return` | Simple adjusted-price return, next open to signal+10 close; blank if missing |
| `execution_status` | Optional `clear`, `risk` or `unknown`; default `unknown` |

Prices, adjustment method, session calendar and point-in-time universe are the input producer's
responsibility. `clear` only records the producer's coarse screen and never proves a fill.
The CSV does not carry enough information to verify label timing, dividends or corporate actions.
Do not send private inputs to public CI.

Let `k = floor(n/5)`. Remove the lowest `k` day-reversal scores, which are the highest
past intraday-return securities. Baseline selects the highest `k` total-reversal scores.
Ascending exclusion ties use symbol order; descending selection ties use reverse symbol order.
The filter and baseline always use signal-date features, with no return-based selection.

`filtered_cash` keeps surviving baseline positions at their original `1/k` weights and assigns
the rest to zero-return cash. `filtered_refill` selects `k` positions among nonexcluded securities.
Cash interest, costs, portfolio overlap, cash/share accounting, order queues, delayed exits,
shorting and actual execution are not simulated.

A missing held-position return makes the whole basket reference missing. The benchmark
is an equal-weight full-cohort reference, also missing if any component lacks a return.
Excess requires both references. CSV blanks preserve unavailable values; they are not zero returns.
Risk and unknown counts may remain positive even when a reference price is present.

`daily.csv` records each variant's exposure, missing marks and reference returns.
`receipt.json` records schema `random-strategies.fixed-filter.v1`, input/source hashes, fixed
fractions and whether input is synthetic. It does not prove a fresh holdout or executable performance.
