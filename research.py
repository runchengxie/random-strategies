"""Fixed filter diagnostics. All returns are price references, not account PnL."""

import argparse
import csv
import hashlib
import json
import math
import random
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path


@dataclass(frozen=True)
class Observation:
    signal_date: str
    symbol: str
    cohort: str
    day_reversal: float
    total_reversal: float
    forward_return: float | None
    execution_status: str = "unknown"


def read_panel(path: Path) -> list[Observation]:
    rows = []
    seen = set()
    with path.open(encoding="utf-8", newline="") as stream:
        for raw in csv.DictReader(stream):
            day = date.fromisoformat(raw["signal_date"]).isoformat()
            symbol, cohort = raw["symbol"].strip(), raw["cohort"].strip()
            key = day, symbol, cohort
            if not symbol or not cohort or key in seen:
                raise ValueError("Empty identifiers or duplicate observation")
            seen.add(key)
            value = raw["forward_return"].strip()
            status = raw.get("execution_status", "unknown").strip()
            row = Observation(
                day,
                symbol,
                cohort,
                float(raw["day_reversal"]),
                float(raw["total_reversal"]),
                float(value) if value else None,
                status,
            )
            if not all(math.isfinite(x) for x in (row.day_reversal, row.total_reversal)):
                raise ValueError("Signals must be finite")
            if row.forward_return is not None and (
                not math.isfinite(row.forward_return) or row.forward_return < -1
            ):
                raise ValueError("Return must be blank or finite and at least -1")
            if status not in {"clear", "risk", "unknown"}:
                raise ValueError("Unknown execution_status")
            rows.append(row)
    if not rows:
        raise ValueError("Input panel is empty")
    return rows


def evaluate(rows: list[Observation]) -> list[dict]:
    groups = defaultdict(list)
    for row in rows:
        groups[row.cohort, row.signal_date].append(row)
    results = []
    for (cohort, day), group in sorted(groups.items()):
        if len(group) < 10:
            raise ValueError("Each cohort/date needs at least ten observations")
        count = len(group) // 5
        # Low day-reversal scores are past intraday winners.
        excluded = {
            r.symbol for r in sorted(group, key=lambda r: (r.day_reversal, r.symbol))[:count]
        }
        ranked = sorted(group, key=lambda r: (r.total_reversal, r.symbol), reverse=True)
        baseline = ranked[:count]
        retained = [r for r in baseline if r.symbol not in excluded]
        refill = [r for r in ranked if r.symbol not in excluded][:count]
        complete = all(r.forward_return is not None for r in group)
        benchmark = (
            math.fsum(r.forward_return for r in group if r.forward_return is not None) / len(group)
            if complete
            else None
        )
        for variant, selected in [
            ("baseline", baseline),
            ("filtered_cash", retained),
            ("filtered_refill", refill),
        ]:
            missing = sum(r.forward_return is None for r in selected)
            reference = (
                math.fsum(
                    r.forward_return / count for r in selected if r.forward_return is not None
                )
                if not missing
                else None
            )
            results.append(
                {
                    "cohort": cohort,
                    "signal_date": day,
                    "variant": variant,
                    "universe_count": len(group),
                    "baseline_positions": count,
                    "positions": len(selected),
                    "excluded_baseline_positions": count - len(retained),
                    "invested_weight": len(selected) / count,
                    "cash_weight": 1 - len(selected) / count,
                    "missing_positions": missing,
                    "execution_risk_positions": sum(r.execution_status == "risk" for r in selected),
                    "execution_unknown_positions": sum(
                        r.execution_status == "unknown" for r in selected
                    ),
                    "price_reference_return": reference,
                    "benchmark_reference_return": benchmark,
                    "excess_reference_return": (
                        reference - benchmark
                        if reference is not None and benchmark is not None
                        else None
                    ),
                    "executable_performance_supported": False,
                }
            )
    return results


def demo() -> list[Observation]:
    rng = random.Random(1729)
    return [
        Observation(
            (date(2020, 1, 1) + timedelta(days=i)).isoformat(),
            f"SYNTH-{j:03}",
            "synthetic",
            rng.gauss(0, 1),
            rng.gauss(0, 1),
            rng.gauss(0, 0.03),
            "unknown",
        )
        for i in range(24)
        for j in range(30)
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path)
    source.add_argument("--demo", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    output = args.output.resolve()
    if output.is_relative_to(root):
        parser.error("Output must be outside the source checkout")
    observations = demo() if args.demo else read_panel(args.input)
    result = evaluate(observations)
    # Refuse existing destinations to preserve previous research receipts.
    output.mkdir(parents=True, exist_ok=False)
    with (output / "daily.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(result[0]))
        writer.writeheader()
        writer.writerows(result)
    receipt = {
        "schema": "random-strategies.fixed-filter.v1",
        "synthetic": args.demo,
        "input_sha256": None if args.demo else hashlib.sha256(args.input.read_bytes()).hexdigest(),
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "observations": len(observations),
        "daily_variant_rows": len(result),
        "parameters": {"selection_fraction": 0.2, "exclusion_fraction": 0.2},
        "executable_performance_supported": False,
    }
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "completed", "synthetic": args.demo, "rows": len(result)}))


if __name__ == "__main__":
    main()
