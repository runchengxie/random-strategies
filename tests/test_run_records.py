import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RunRecordTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, *map(str, args)], cwd=ROOT, capture_output=True, text=True
        )

    def test_demo_receipt_preserves_legacy_outputs_and_hashes(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "demo"
            result = self.run_cli("experiment.py", "--demo", "--output", output)
            self.assertEqual(result.returncode, 0, result.stderr)
            receipt = json.loads((output / "run-receipt.json").read_text())
            self.assertEqual(receipt["schema"], "random-strategies.run.v1")
            self.assertEqual(receipt["status"], "completed")
            self.assertTrue(receipt["synthetic"])
            self.assertFalse(receipt["executable_performance_supported"])
            legacy = json.loads((output / "diagnostics/receipt.json").read_text())
            self.assertEqual(legacy["schema"], "random-strategies.fixed-filter.v1")
            self.assertEqual(
                receipt["source"]["files"]["research.py"],
                hashlib.sha256((ROOT / "research.py").read_bytes()).hexdigest(),
            )
            before = (output / "run-receipt.json").read_bytes()
            self.assertNotEqual(
                self.run_cli("experiment.py", "--demo", "--output", output).returncode, 0
            )
            self.assertEqual(before, (output / "run-receipt.json").read_bytes())

    def test_failed_input_is_snapshotted_and_failure_is_retained(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "bad.csv"
            source.write_text("invalid,input\n1,2\n")
            output = Path(temp) / "failed"
            result = self.run_cli("experiment.py", "--input", source, "--output", output)
            self.assertNotEqual(result.returncode, 0)
            receipt = json.loads((output / "run-receipt.json").read_text())
            self.assertEqual(receipt["status"], "failed")
            self.assertTrue(receipt["failures"])
            self.assertEqual(
                receipt["inputs"]["panel.csv"], hashlib.sha256(source.read_bytes()).hexdigest()
            )
            self.assertEqual(source.read_bytes(), (output / "inputs/panel.csv").read_bytes())
            self.assertTrue((output / "stderr.log").read_text())

    def signals(self, root, extra=""):
        path = root / "signals.csv"
        with path.open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(
                [
                    "signal_date",
                    "symbol",
                    "cohort",
                    "day_reversal",
                    "total_reversal",
                    "signal_status",
                    "execution_status",
                ]
                + ([extra] if extra else [])
            )
            for i in range(10):
                writer.writerow(
                    ["2000-01-03", f"S{i}", "synthetic", i, -i, "available", "unknown"]
                    + ([0.5] if extra else [])
                )
            writer.writerow(
                ["2000-01-03", "MISSING", "synthetic", "", "", "missing", "suspended"]
                + ([""] if extra else [])
            )
        return path

    def freeze(self, root, extra="", tail=True):
        calendar = root / "calendar.csv"
        calendar.write_text(
            "trade_date\n" + "\n".join(f"2000-01-{i:02}" for i in range(3, 15 if tail else 6))
        )
        return self.run_cli(
            "shadow.py",
            "freeze",
            "--signals",
            self.signals(root, extra),
            "--calendar",
            calendar,
            "--synthetic",
            "--output",
            root / "plan",
        )

    def test_freeze_preserves_coverage_dates_and_fixed_weights(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            result = self.freeze(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            plan = json.loads((root / "plan/plan.json").read_text())
            group = plan["groups"][0]
            self.assertEqual(
                (group["entry_date"], group["exit_date"]), ("2000-01-04", "2000-01-13")
            )
            self.assertEqual((group["universe_count"], group["missing_signals"]), (11, 1))
            self.assertEqual(group["timing"], "retrospective")
            baseline = [p for p in plan["positions"] if p["variant"] == "baseline"]
            refill = [p for p in plan["positions"] if p["variant"] == "filtered_refill"]
            self.assertEqual([p["symbol"] for p in baseline], ["S0", "S1"])
            self.assertEqual([p["symbol"] for p in refill], ["S2", "S3"])
            self.assertEqual([p["weight"] for p in baseline], [0.5, 0.5])
            self.assertEqual(group["cash_weights"]["filtered_cash"], 1)
            self.assertIn("MISSING", (root / "plan/inputs/signals.csv").read_text())

    def test_freeze_rejects_future_labels_and_short_calendar_with_failure_receipts(self):
        for extra, tail in [("forward_return", True), ("", False)]:
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                result = self.freeze(root, extra, tail)
                self.assertNotEqual(result.returncode, 0)
                receipt = json.loads((root / "plan/run-receipt.json").read_text())
                self.assertEqual(receipt["status"], "failed")
                self.assertFalse((root / "plan/plan.json").exists())

    def checkpoint(self, root, as_of, missing=False):
        prices = root / "prices.csv"
        with prices.open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(
                ["trade_date", "symbol", "open", "close", "adj_factor", "execution_status"]
            )
            for symbol in ["S0", "S1", "S2", "S3"]:
                writer.writerow(["2000-01-04", symbol, 100, 100, 1, "clear"])
                if not (missing and symbol == "S0"):
                    writer.writerow(["2000-01-13", symbol, 55, 55, 2, "unknown"])
        return self.run_cli(
            "shadow.py",
            "checkpoint",
            "--plan",
            root / "plan/plan.json",
            "--prices",
            prices,
            "--as-of",
            as_of,
            "--output",
            root / "checkpoint",
        )

    def test_checkpoint_uses_one_vintage_factors_and_preserves_unknown_execution(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.assertEqual(self.freeze(root).returncode, 0)
            before = (root / "plan/plan.json").read_bytes()
            result = self.checkpoint(root, "2000-01-13")
            self.assertEqual(result.returncode, 0, result.stderr)
            marks = json.loads((root / "checkpoint/checkpoint.json").read_text())["positions"]
            self.assertAlmostEqual(marks[0]["price_reference_return"], 0.1)
            self.assertEqual(marks[0]["state"], "execution_unknown")
            self.assertEqual(before, (root / "plan/plan.json").read_bytes())

    def test_missing_exit_does_not_become_zero_or_renormalize(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.assertEqual(self.freeze(root).returncode, 0)
            result = self.checkpoint(root, "2000-01-13", missing=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads((root / "checkpoint/checkpoint.json").read_text())
            self.assertIsNone(data["baskets"][0]["price_reference_return"])
            self.assertEqual(data["positions"][0]["state"], "missing_price")

    def test_checkpoint_rejects_future_rows_and_changed_plan(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.assertEqual(self.freeze(root).returncode, 0)
            result = self.checkpoint(root, "2000-01-05")
            self.assertNotEqual(result.returncode, 0)
            receipt = json.loads((root / "checkpoint/run-receipt.json").read_text())
            self.assertEqual(receipt["status"], "failed")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.assertEqual(self.freeze(root).returncode, 0)
            plan = root / "plan/plan.json"
            plan.write_text(plan.read_text() + " ")
            self.assertNotEqual(self.checkpoint(root, "2000-01-13").returncode, 0)

    def test_output_inside_checkout_is_rejected(self):
        result = self.run_cli("experiment.py", "--demo", "--output", ROOT / "_run_output")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((ROOT / "_run_output").exists())

    def test_pending_checkpoint_accepts_empty_price_snapshot(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.assertEqual(self.freeze(root).returncode, 0)
            prices = root / "empty.csv"
            prices.write_text("trade_date,symbol,open,close,adj_factor,execution_status\n")
            result = self.run_cli(
                "shadow.py",
                "checkpoint",
                "--plan",
                root / "plan/plan.json",
                "--prices",
                prices,
                "--as-of",
                "2000-01-03",
                "--output",
                root / "pending",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads((root / "pending/checkpoint.json").read_text())
            self.assertTrue(all(mark["state"] == "pending" for mark in data["positions"]))
            self.assertTrue(
                all(basket["price_reference_return"] is None for basket in data["baskets"])
            )

    def test_suspended_entry_preserves_risk_and_missing_snapshot_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.assertEqual(self.freeze(root).returncode, 0)
            self.assertEqual(self.checkpoint(root, "2000-01-13").returncode, 0)
            prices = root / "prices.csv"
            prices.write_text(prices.read_text().replace(",clear", ",suspended"))
            result = self.run_cli(
                "shadow.py",
                "checkpoint",
                "--plan",
                root / "plan/plan.json",
                "--prices",
                prices,
                "--as-of",
                "2000-01-13",
                "--output",
                root / "risk",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads((root / "risk/checkpoint.json").read_text())
            self.assertTrue(all(mark["state"] == "execution_risk" for mark in data["positions"]))
            result = self.run_cli(
                "experiment.py", "--input", root / "absent.csv", "--output", root / "failure"
            )
            self.assertNotEqual(result.returncode, 0)
            receipt = json.loads((root / "failure/run-receipt.json").read_text())
            self.assertEqual(receipt["status"], "failed")
