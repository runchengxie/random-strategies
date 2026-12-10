# Reversal across activity states

[简体中文](reversal-context.zh-CN.md)

Question: Does a fixed reversal/exclusion comparison differ across predeclared activity states?
This is a protocol, without a public context runner or market-performance evidence.

Relative traded amount compares current activity with a baseline ending before the current session.
Freeze the window and state boundaries externally before outcomes. Check zeros, missing sessions
and corporate actions. The ratio mixes price and trading quantity; it does not identify investor
crowding, turnover, fund flows or a causal mechanism. Use current-session data after the close
and declare the subsequent execution clock. Keep universe, signals and targets comparable.
Missing activity features remain explicit and define the restricted sample.

One design ranks and applies exclusion separately inside each predeclared state. Each state has
its own baseline, filtered-cash and filtered-refill baskets. This changes the ranking population;
splitting one full-universe basket after selection is a different design. Do not switch designs
after inspecting results.

Report all increments and a direct high-state minus low-state contrast of the same increment.
A positive result in one state and an uncertain result in another cannot establish a state
difference. Compare size, sector and price-trend composition before adopting a condition.
Retain declared null and negative outcomes.

Preserve weights and missing marks using the [fixed-filter contract](../contracts.md).
Overlapping labels need dependence-aware uncertainty. Date-block resampling should retain missing
dates in their original positions and disclose incomplete-draw handling. Report sample counts and
multiplicity scope; an unadjusted interval alone cannot select a production gate.

Pause adoption when direct contrasts are unstable, price/size exposure explains the pattern or
coverage is inadequate. Exploratory diagnostics can continue with those limits visible. Resume
efficacy claims with frozen independent validation and supported execution accounting.
This protocol installs no scheduler and places no orders.
