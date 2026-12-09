import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CatalogTests(unittest.TestCase):
    def entry(self):
        return {
            "id": "example-v1",
            "topic": "return_signals",
            "stage": "protocol",
            "title": {"en": "Example <script>alert(1)</script>", "zh-CN": "示例"},
            "summary": {"en": "Synthetic research question."},
            "question": {"en": "Does the hypothesis survive controls?"},
            "next_step": {"en": "Freeze an experiment."},
            "docs": {"en": "docs/contracts.md", "zh-CN": "docs/contracts.zh-CN.md"},
        }

    def run_build(self, catalog, output):
        return subprocess.run(
            [
                sys.executable,
                "scripts/build_catalog.py",
                "--catalog",
                str(catalog),
                "--output",
                str(output),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )

    def test_build_is_allowlisted_and_escapes_content(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            catalog = root / "catalog"
            catalog.mkdir()
            (catalog / "example.json").write_text(json.dumps(self.entry()), encoding="utf-8")
            (catalog / "private.txt").write_text("DO NOT COPY", encoding="utf-8")
            output = root / "site"
            result = self.run_build(catalog, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                {p.name for p in output.iterdir()},
                {
                    "index.html",
                    "styles.css",
                    "app.js",
                    "catalog-core.mjs",
                    "catalog.json",
                    "locales.json",
                    ".nojekyll",
                    "theme.js",
                    "entries",
                },
            )
            html = (output / "index.html").read_text(encoding="utf-8")
            self.assertIn("&lt;script&gt;", html)
            self.assertNotIn("<script>alert", html)
            data = json.loads((output / "catalog.json").read_text(encoding="utf-8"))
            self.assertEqual(data["schema"], "random-strategies.catalog.v1")
            self.assertEqual(data["entries"][0]["id"], "example-v1")
            self.assertEqual(data["entries"][0]["title"]["zh-CN"], "示例")
            detail = (output / "entries/example-v1/index.html").read_text(encoding="utf-8")
            self.assertIn('src="../../theme.js"', detail)
            self.assertIn('href="../../styles.css"', detail)
            self.assertIn('data-entry-id="example-v1"', detail)
            self.assertIn("&lt;script&gt;", detail)
            self.assertNotIn("<script>alert", detail)
            self.assertIn("Not specified", detail)
            self.assertIn('href="entries/example-v1/"', html)
            self.assertNotEqual(self.run_build(catalog, output).returncode, 0)

    def test_detail_fields_are_localized_and_escaped(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            catalog = root / "catalog"
            catalog.mkdir()
            item = self.entry()
            for field in ["method", "public_evidence", "stop_condition"]:
                item[field] = {"en": "Public <b>text</b>", "zh-CN": "公开说明"}
            (catalog / "example.json").write_text(json.dumps(item), encoding="utf-8")
            result = self.run_build(catalog, root / "site")
            self.assertEqual(result.returncode, 0, result.stderr)
            detail = (root / "site/entries/example-v1/index.html").read_text(encoding="utf-8")
            self.assertIn("Public &lt;b&gt;text&lt;/b&gt;", detail)
            self.assertNotIn("Public <b>", detail)
            item["method"] = {"zh-CN": "missing English"}
            (catalog / "example.json").write_text(json.dumps(item), encoding="utf-8")
            self.assertNotEqual(self.run_build(catalog, root / "invalid").returncode, 0)
            self.assertFalse((root / "invalid").exists())

    def test_rejects_private_fields_before_creating_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            catalog = root / "catalog"
            catalog.mkdir()
            item = self.entry()
            item["private_source"] = "sensitive-value"
            (catalog / "example.json").write_text(json.dumps(item), encoding="utf-8")
            result = self.run_build(catalog, root / "site")
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("sensitive-value", result.stderr)
            self.assertFalse((root / "site").exists())

    def test_rejects_path_escape_and_unknown_stage(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            catalog = root / "catalog"
            catalog.mkdir()
            for field, value in [("docs", {"en": "../secret.md"}), ("stage", "proven_alpha")]:
                item = self.entry()
                item[field] = value
                (catalog / "example.json").write_text(json.dumps(item), encoding="utf-8")
                self.assertNotEqual(self.run_build(catalog, root / "site").returncode, 0)
                self.assertFalse((root / "site").exists())

    def test_output_must_be_external(self):
        result = self.run_build(ROOT / "catalog", ROOT / "_test_catalog_output")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((ROOT / "_test_catalog_output").exists())


if __name__ == "__main__":
    unittest.main()
