# Dividend-sustainability data readiness

[简体中文](dividends.zh-CN.md)

Hypothesis: dividend stability and financial coverage may distinguish sustainable payouts within a
high-yield universe. Before defining a strategy, verify both economic fields and historical availability.

Keep proposal announcement, approval, implementation announcement, ex-date and payment date as
separate events. A future scheduled payment is not a completed payment. Do not count successive
proposal stages as multiple dividends. Missing issuer coverage does not establish a zero dividend.

Financial statements need report period, disclosure time, observation time and revision identity.
Today’s revised historical report is not proof of what an investor observed on the original date.
Replay observed versions, and preserve the first usable session convention explicitly.

Candidate fields include per-share cash dividends, operating cash flow, profit attributable to owners,
cash and liabilities. Check cumulative versus quarterly reporting and consistent share/currency units.
Financial companies require a separately justified treatment of cash-flow coverage. Yield alone does
not establish sustainable payouts, future cash receipts or a return advantage.

Inventory actual files, schemas, nulls, duplicated event projections, date coverage and update lags.
Sampled schemas cannot certify full history. Record any newer retained vintage separately from the
version actually consumed; do not upgrade an alias merely to complete an audit. Missing vintage or
payment semantics should limit the evidence claim rather than be filled with assumed dates.
This is a readiness checklist, not an implemented dividend strategy.

## Cash-flow quality and payout coverage

Operating cash flow divided by positive consolidated net income is a cash-conversion proxy;
dividing by positive revenue gives cash-flow margin. Match report periods, consolidation scope
and currency units. Record negative denominators and missing data. These describe earnings quality
and do not measure common-share dividend coverage.

Actual coverage requires the correct shareholder cash amount and payment period. Combined cash-flow
fields for dividends, profit distributions and interest can include debt service and minority
distributions. Do not use them as common-share payouts without a verified decomposition. Annual
and interim dividends can refer to different earnings periods; keep stages and payments separate.
A descriptive cash-quality audit can proceed before payout or return tests with its limited claim explicit.
