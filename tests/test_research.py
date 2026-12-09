import csv
import json
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from research import Observation, demo, evaluate, read_panel


class FilterTests(unittest.TestCase):
    def panel(self):
        return [
            Observation("2020-01-01", str(i), "test", i, -i, i / 100, "clear") for i in range(10)
        ]

    def test_cash_keeps_original_weights_and_refill_keeps_budget(self):
        rows = {r["variant"]: r for r in evaluate(self.panel())}
        self.assertEqual(rows["baseline"]["price_reference_return"], 0.005)
        self.assertEqual(rows["filtered_cash"]["cash_weight"], 1)
        self.assertEqual(rows["filtered_cash"]["price_reference_return"], 0)
        self.assertEqual(rows["filtered_refill"]["positions"], 2)
        self.assertEqual(rows["filtered_refill"]["price_reference_return"], 0.025)

    def test_missing_position_is_not_renormalized(self):
        panel = self.panel()
        panel[0] = replace(panel[0], forward_return=None)
        rows = {r["variant"]: r for r in evaluate(panel)}
        self.assertIsNone(rows["baseline"]["price_reference_return"])
        self.assertIsNone(rows["filtered_refill"]["excess_reference_return"])
        self.assertEqual(rows["filtered_refill"]["price_reference_return"], 0.025)

    def test_future_values_do_not_change_selection_or_exposure(self):
        a = evaluate(self.panel())
        b = evaluate([replace(r, forward_return=-0.5) for r in self.panel()])
        for first, second in zip(a, b, strict=True):
            for key in ("positions", "excluded_baseline_positions", "cash_weight"):
                self.assertEqual(first[key], second[key])

    def test_execution_flags_remain_visible(self):
        panel = self.panel()
        panel[0] = replace(panel[0], execution_status="risk")
        row = evaluate(panel)[0]
        self.assertEqual(row["execution_risk_positions"], 1)
        self.assertFalse(row["executable_performance_supported"])

    def test_input_rejects_duplicates(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "input.csv"
            path.write_text(
                "signal_date,symbol,cohort,day_reversal,total_reversal,forward_return\n"
                "2020-01-01,S,A,1,1,0.1\n2020-01-01,S,A,1,1,0.1\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                read_panel(path)

    def test_cli_demo_and_existing_output_protection(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "demo"
            command = [sys.executable, "research.py", "--demo", "--output", str(out)]
            run = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            receipt = json.loads((out / "receipt.json").read_text())
            self.assertTrue(receipt["synthetic"])
            with (out / "daily.csv").open(newline="") as stream:
                self.assertEqual(len(list(csv.DictReader(stream))), 72)
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)

    def test_order_independence(self):
        self.assertEqual(evaluate(self.panel()), evaluate(list(reversed(self.panel()))))

    def test_small_sample_rejected(self):
        with self.assertRaises(ValueError):
            evaluate(self.panel()[:9])

    def test_demo_is_deterministic(self):
        self.assertEqual(demo(), demo())


if __name__ == "__main__":
    unittest.main()
