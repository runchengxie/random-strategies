# Experiment index

[简体中文](index.zh-CN.md)

This index describes public methods and their evidence stage. Private market runs and conversation
sources remain external. A documented protocol or synthetic CI result does not establish market alpha.

| ID | Question and method | Public evidence | Main open question |
|---|---|---|---|
| `fixed-filter-v1` | Does excluding past intraday winners change a total-reversal basket? Compare cash and refill variants. | [CLI contract](../contracts.md), synthetic tests and CI are available. Real-data results are not published. | Do reference-price differences survive account execution and costs? |
| `turnover-quintiles-v1` | Does past average turnover rank future returns? Compare five bins with fixed size/amount exclusions. | [Protocol](turnover.md) is documented. This repository has no turnover runner or published market evidence. | Are results related to size, market state or execution conditions? |
| `dividend-quality-v1` | Does payout sustainability add information to dividend yield? | [Readiness requirements](dividends.md) are documented. No dividend strategy is implemented here. | Are announcement, payment and revision histories adequate for historical replay? |

Record each external run's universe, dates, immutable source/input identities, failed cases and actual
validation separately. Keep a private link from a hypothesis to its source material. Publishing a real
result requires a separate permissions and provenance review; this index never implies publication.
