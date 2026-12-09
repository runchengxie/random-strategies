"""Run the unchanged fixed-filter CLI with external snapshots and a unified receipt."""

import argparse
import subprocess
import sys
from pathlib import Path

from run_records import ROOT, run_task


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true")
    source.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    def operation(output, receipt):
        command = [sys.executable, str(ROOT / "research.py")]
        command += ["--demo"] if args.demo else ["--input", str(output / "inputs/panel.csv")]
        command += ["--output", str(output / "diagnostics")]
        result = subprocess.run(command, capture_output=True, text=True)
        (output / "stdout.log").write_text(result.stdout, encoding="utf-8")
        (output / "stderr.log").write_text(result.stderr, encoding="utf-8")
        receipt["child_exit_code"] = result.returncode
        if result.returncode:
            raise RuntimeError("Fixed-filter runner failed; see stderr.log")

    try:
        return run_task(
            args.output,
            "fixed-filter-v1",
            "Intraday-winner exclusion adds information to a fixed total-reversal basket.",
            {"selection_fraction": 0.2, "exclusion_fraction": 0.2},
            {} if args.demo else {"panel.csv": args.input},
            ["experiment.py", "run_records.py", "research.py"],
            args.demo,
            operation,
        )
    except (OSError, ValueError) as error:
        parser.exit(2, f"experiment: {error}\n")


if __name__ == "__main__":
    sys.exit(main())
