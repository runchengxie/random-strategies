# Run records and shadow tracking implementation plan

Goal: Retain reproducible success and failure receipts and immutable paper plans before labels mature.

Architecture: Keep the standalone `research.py` contract unchanged. A new `experiment.py` wrapper
snapshots external input and invokes it. Shared `run_records.py` records hashes, source revision,
parameters, timestamps, failure states and artifact hashes. `shadow.py` freezes signals with an
explicit open-session calendar, then writes separate observation checkpoints using one price vintage.

Tech stack: Python 3.11+ standard library and unittest. No runtime dependencies or persistent jobs.

## Tasks

- [x] Add failing integration tests for receipts, input snapshots and failure preservation.
- [x] Implement wrapper and shared receipt helpers; preserve original CLI and schema.
- [x] Test and implement freeze plans with fixed quintiles, missing coverage and ten-session dates.
- [x] Test and implement checkpoints with pending/missing/risk states and reference prices.
- [x] Document input contracts, CLI examples, evidence limits and manual operation in English/Chinese.
- [x] Run full checks and synthetic CLI builds against integrated main.
- [ ] Deliver via PR and exercise the merged tools externally.
- [ ] Exercise merged tools and freeze a private first observation.

## Review focus

Never overwrite an output or write into a source checkout. Failure receipts must not mask failure
exit codes. Snapshot/hash the bytes actually consumed. Signal CSVs reject future-label fields.
Plans record actual creation time and cannot claim retrospective data as prospective.
Checkpoints verify the frozen plan hash, preserve missing marks, and use raw prices and factors
from the same supplied vintage. Risk and unknown execution never become claims of actual fills.

Local verification: 24 Python tests, 7 Node tests, Ruff lint/format, JavaScript syntax and default three-entry build passed. The standalone research.py has no diff. Failures and pending-price observations are covered.
