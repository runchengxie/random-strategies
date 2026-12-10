# ETF flows and premiums

[简体中文](etf-flows.zh-CN.md)

Question: Do concentrated subscriptions or unusually large premiums contain information about
later ETF reference returns? This is a readiness protocol, without a public strategy or market result.

Subscription activity requires historical shares with units, split adjustments and publication
times. A declared change in split-adjusted shares measures net creation/redemption activity;
multiplying by appropriately timed NAV gives an approximate cash-flow measure. Keep that timing
explicit. Trading volume describes secondary-market activity and cannot identify net creations.
Fund assets can also increase through price changes.

Premiums require price and comparable unit NAV or IOPV. Align valuation date, publication time,
currency and underlying-market hours. Price versus stale or future NAV does not establish a
contemporaneous executable premium. Cross-border funds need explicit FX and holiday treatment.
Attribute price-return versus NAV-return differences separately.

Inventory actual files, schemas, revisions, date coverage and lags. API documentation cannot
establish local permission or complete history. Tushare's [share contract](https://tushare.pro/document/2?doc_id=207)
uses ten-thousand units; its [NAV contract](https://tushare.pro/document/2?doc_id=119) distinguishes
NAV date from announcement date. Verify access requirements when acquiring data. This project
does not acquire these datasets automatically.

Freeze flow windows, comparison funds and horizons before outcomes. Separate persistence from
reversal hypotheses and retain all declared horizons. Compare recent prices and underlying exposures.
Suspended creations, settlement, fees, borrowing and price limits constrain execution; historical
premiums cannot be treated directly as arbitrage profits.

Pause flow tests without reliable shares and premium tests without aligned NAV/IOPV. Resume
after field semantics, availability and execution constraints are verified. Price-only activity
research is a separate question and needs its own protocol.

[Frazzini and Lamont (2008)](https://www.aqr.com/insights/research/journal-article/dumb-money-mutual-fund-flows-and-the-crosssection-of-stock-returns)
studied mutual-fund flows and stock returns. That setting motivates a question, without establishing
an ETF daily-flow signal or its transfer to another market.
