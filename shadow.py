"""Freeze paper plans and record reference-price checkpoints without placing orders."""

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from run_records import digest, run_task, write_json

SIGNAL_FIELDS = {
    "signal_date",
    "symbol",
    "cohort",
    "day_reversal",
    "total_reversal",
    "signal_status",
    "execution_status",
}
PRICE_FIELDS = {"trade_date", "symbol", "open", "close", "adj_factor", "execution_status"}
EXECUTION = {"clear", "risk", "unknown", "suspended", "at_limit"}
VARIANTS = ("baseline", "filtered_cash", "filtered_refill")


def today() -> date:
    return datetime.now(timezone(timedelta(hours=8))).date()


def read_csv(path: Path, fields: set[str], *, allow_empty: bool = False) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if (
            reader.fieldnames is None
            or len(reader.fieldnames) != len(fields)
            or set(reader.fieldnames) != fields
        ):
            raise ValueError("CSV fields must match the documented contract exactly")
        rows = list(reader)
    if (not rows and not allow_empty) or any(None in row or None in row.values() for row in rows):
        raise ValueError("CSV must contain complete rows")
    return rows


def positive(value: str) -> float | None:
    if not value.strip():
        return None
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise ValueError("Prices and factors must be positive finite values or blank")
    return number


def freeze(output: Path, receipt: dict) -> None:
    rows = read_csv(output / "inputs/signals.csv", SIGNAL_FIELDS)
    calendar = [
        date.fromisoformat(row["trade_date"])
        for row in read_csv(output / "inputs/calendar.csv", {"trade_date"})
    ]
    if calendar != sorted(set(calendar)):
        raise ValueError("Calendar must contain unique ascending open-session dates")
    groups = defaultdict(list)
    seen = set()
    for row in rows:
        signal_date = date.fromisoformat(row["signal_date"])
        if signal_date > today() or not row["symbol"].strip() or not row["cohort"].strip():
            raise ValueError("Invalid signal date or identifiers")
        key = row["cohort"], row["signal_date"], row["symbol"]
        if key in seen or row["execution_status"] not in EXECUTION:
            raise ValueError("Duplicate signal or unknown execution status")
        seen.add(key)
        if row["signal_status"] == "available":
            for field in ("day_reversal", "total_reversal"):
                row[field] = float(row[field])
                if not math.isfinite(row[field]):
                    raise ValueError("Available signals must be finite")
        elif row["signal_status"] != "missing" or row["day_reversal"] or row["total_reversal"]:
            raise ValueError("Missing signals require blank values and missing status")
        groups[row["cohort"], row["signal_date"]].append(row)
    plan = {
        "schema": "random-strategies.shadow-plan.v1",
        "created_at_utc": receipt["started_at_utc"],
        "synthetic": receipt["synthetic"],
        "parameters": receipt["parameters"],
        "groups": [],
        "positions": [],
        "executable_performance_supported": False,
    }
    created_date = (
        datetime.fromisoformat(receipt["started_at_utc"])
        .astimezone(timezone(timedelta(hours=8)))
        .date()
    )
    for (cohort, day), group in sorted(groups.items()):
        signal_date = date.fromisoformat(day)
        future = [value for value in calendar if value > signal_date]
        if signal_date not in calendar or len(future) < 10:
            raise ValueError("Calendar must include signal date and ten subsequent open sessions")
        valid = [row for row in group if row["signal_status"] == "available"]
        count = len(valid) // 5 if len(valid) >= 10 else 0
        excluded = {
            row["symbol"]
            for row in sorted(valid, key=lambda row: (row["day_reversal"], row["symbol"]))[:count]
        }
        ranked = sorted(valid, key=lambda row: (row["total_reversal"], row["symbol"]), reverse=True)
        baseline = ranked[:count]
        retained = [row for row in baseline if row["symbol"] not in excluded]
        refill = [row for row in ranked if row["symbol"] not in excluded][:count]
        selected = dict(zip(VARIANTS, [baseline, retained, refill], strict=True))
        info = {
            "cohort": cohort,
            "signal_date": day,
            "entry_date": future[0].isoformat(),
            "exit_date": future[9].isoformat(),
            "universe_count": len(group),
            "available_signals": len(valid),
            "missing_signals": len(group) - len(valid),
            "baseline_positions": count,
            "planning_state": "insufficient_signals"
            if not count
            else ("partial_universe" if len(valid) < len(group) else "complete"),
            "timing": "pre_entry_snapshot" if created_date < future[0] else "retrospective",
            "cash_weights": {
                variant: 1 - len(items) / count if count else 1
                for variant, items in selected.items()
            },
        }
        plan["groups"].append(info)
        for variant, items in selected.items():
            for row in items:
                plan["positions"].append(
                    {
                        "cohort": cohort,
                        "signal_date": day,
                        "entry_date": info["entry_date"],
                        "exit_date": info["exit_date"],
                        "variant": variant,
                        "symbol": row["symbol"],
                        "weight": 1 / count,
                        "signal_execution_status": row["execution_status"],
                    }
                )
    write_json(output / "plan.json", plan)


def checkpoint(output: Path, receipt: dict, as_of: date) -> None:
    if as_of > today():
        raise ValueError("Observation date cannot be in the future")
    plan_path = output / "inputs/plan.json"
    frozen_receipt = json.loads((output / "inputs/freeze-receipt.json").read_text(encoding="utf-8"))
    if (
        frozen_receipt["status"] != "completed"
        or frozen_receipt["experiment"] != "shadow-freeze-v1"
        or frozen_receipt["artifacts"]["plan.json"] != digest(plan_path)
    ):
        raise ValueError("Plan does not match its completed freeze receipt")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    if plan["schema"] != "random-strategies.shadow-plan.v1":
        raise ValueError("Unsupported plan schema")
    receipt["synthetic"] = plan["synthetic"]
    prices = {}
    for row in read_csv(output / "inputs/prices.csv", PRICE_FIELDS, allow_empty=True):
        day = date.fromisoformat(row["trade_date"])
        key = row["trade_date"], row["symbol"]
        if day > as_of or key in prices or not row["symbol"].strip():
            raise ValueError("Duplicate, future or invalid price row")
        if row["execution_status"] not in EXECUTION:
            raise ValueError("Unknown execution status")
        prices[key] = {field: positive(row[field]) for field in ("open", "close", "adj_factor")}
        prices[key]["execution_status"] = row["execution_status"]
    marks = []
    for position in plan["positions"]:
        mark = dict(position, price_reference_return=None, state="pending")
        entry = prices.get((position["entry_date"], position["symbol"]))
        exit_mark = prices.get((position["exit_date"], position["symbol"]))
        mark["entry_execution_status"] = entry["execution_status"] if entry else "unknown"
        mark["exit_execution_status"] = exit_mark["execution_status"] if exit_mark else "unknown"
        if as_of >= date.fromisoformat(position["exit_date"]):
            if (
                not entry
                or not exit_mark
                or any(
                    value is None
                    for value in [
                        entry["open"],
                        entry["adj_factor"],
                        exit_mark["close"],
                        exit_mark["adj_factor"],
                    ]
                )
            ):
                mark["state"] = "missing_price"
            else:
                value = (exit_mark["close"] / entry["open"]) * (
                    exit_mark["adj_factor"] / entry["adj_factor"]
                ) - 1
                if not math.isfinite(value):
                    raise ValueError("Reference return is not finite")
                mark["price_reference_return"] = value
                statuses = {mark["entry_execution_status"], mark["exit_execution_status"]}
                mark["state"] = (
                    "execution_risk"
                    if statuses - {"clear", "unknown"}
                    else ("execution_unknown" if "unknown" in statuses else "reference_only")
                )
        marks.append(mark)
    baskets = []
    for group in plan["groups"]:
        for variant in VARIANTS:
            selected = [
                mark
                for mark in marks
                if mark["cohort"] == group["cohort"]
                and mark["signal_date"] == group["signal_date"]
                and mark["variant"] == variant
            ]
            mature = as_of >= date.fromisoformat(group["exit_date"])
            complete = (
                mature
                and bool(group["baseline_positions"])
                and all(mark["price_reference_return"] is not None for mark in selected)
            )
            baskets.append(
                {
                    "cohort": group["cohort"],
                    "signal_date": group["signal_date"],
                    "variant": variant,
                    "planning_state": group["planning_state"],
                    "timing": group["timing"],
                    "cash_weight": group["cash_weights"][variant],
                    "mature": mature,
                    "missing_positions": sum(mark["state"] == "missing_price" for mark in selected),
                    "execution_risk_positions": sum(
                        mark["state"] == "execution_risk" for mark in selected
                    ),
                    "execution_unknown_positions": sum(
                        mark["state"] == "execution_unknown" for mark in selected
                    ),
                    "price_reference_return": math.fsum(
                        mark["weight"] * mark["price_reference_return"] for mark in selected
                    )
                    if complete
                    else None,
                }
            )
    write_json(
        output / "checkpoint.json",
        {
            "schema": "random-strategies.shadow-checkpoint.v1",
            "as_of": as_of.isoformat(),
            "plan_sha256": digest(plan_path),
            "price_vintage_sha256": receipt["inputs"]["prices.csv"],
            "synthetic": plan["synthetic"],
            "positions": marks,
            "baskets": baskets,
            "executable_performance_supported": False,
        },
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    freeze_parser = sub.add_parser("freeze")
    freeze_parser.add_argument("--signals", type=Path, required=True)
    freeze_parser.add_argument("--calendar", type=Path, required=True)
    freeze_parser.add_argument("--synthetic", action="store_true")
    observe_parser = sub.add_parser("checkpoint")
    observe_parser.add_argument("--plan", type=Path, required=True)
    observe_parser.add_argument("--prices", type=Path, required=True)
    observe_parser.add_argument("--as-of", type=date.fromisoformat, default=today())
    for command in (freeze_parser, observe_parser):
        command.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "freeze":
        inputs = {"signals.csv": args.signals, "calendar.csv": args.calendar}
        params = {"selection_fraction": 0.2, "exclusion_fraction": 0.2, "exit_session": 10}
        operation, forbidden, synthetic = freeze, (), args.synthetic
    else:
        inputs = {
            "plan.json": args.plan,
            "freeze-receipt.json": args.plan.parent / "run-receipt.json",
            "prices.csv": args.prices,
        }
        params = {"as_of": args.as_of.isoformat()}

        def operation(output, receipt):
            checkpoint(output, receipt, args.as_of)

        forbidden, synthetic = (args.plan.parent,), False
    try:
        return run_task(
            args.output,
            f"shadow-{args.command}-v1",
            "Evaluate a frozen fixed-filter plan after ten open sessions without claiming fills.",
            params,
            inputs,
            ["shadow.py", "run_records.py"],
            synthetic,
            operation,
            forbidden,
        )
    except (OSError, ValueError) as error:
        parser.exit(2, f"shadow: {error}\n")


if __name__ == "__main__":
    sys.exit(main())
