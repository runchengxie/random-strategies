# Average-turnover quintiles

[简体中文](turnover.zh-CN.md)

Hypothesis: a low-turnover ranking contains information about subsequent returns. Competing
explanations include size exposure, market state and compensation for execution difficulty.

An independently specified diagnostic uses mean daily turnover over the 20 sessions ending at
signal close. Use a documented share-based turnover percentage, with complete nonnegative inputs.
Keep the free-float definition separate from the ordinary circulating-share definition and from
traded amount. Check provider units against volume/share-count arithmetic where possible.

Split the signal-date eligible universe into five turnover bins. Q1 has low turnover. Freeze the
calendar, universe, feature clock and ten-session next-open-to-close label before reading outcomes.
Retain every bin. Fixed sensitivity slices exclude the smallest 5% by capitalization, the lowest 5%
by lagged median amount and their union, with exclusions known at signal time.

Keep unavailable future prices, suspensions and price-limit diagnostics. Do not filter future failures
out of a claimed investable universe. A basket with a missing component stays missing; never
renormalize survivors. Separate matched-label rank correlations from planned-price basket excess.
Changing a slice can change both its membership and its complete-price dates.

Report low-minus-high paired differences, coverage, size/amount distributions and execution-risk
counts for all predeclared samples. An arbitrary cost subtraction is a sensitivity check, not a
calibrated impact model. Account performance requires explicit orders, costs and delayed exits.
No implementation or market result is included on this page.
