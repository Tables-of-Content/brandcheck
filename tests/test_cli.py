import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / "fixtures"
EXAMPLE = ROOT / "config" / "example_terms.yaml"
ENV = {**os.environ, "PYTHONPATH": str(ROOT)}


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "brandcheck", *args],
        cwd=ROOT,
        env=ENV,
        text=True,
        capture_output=True,
    )


class CliTests(unittest.TestCase):
    def test_clean_file_exits_zero(self):
        result = _run("--config", str(EXAMPLE), str(FIXTURES / "clean.txt"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No hits.", result.stdout)

    def test_flagged_file_exits_one(self):
        result = _run("--config", str(EXAMPLE), str(FIXTURES / "flagged.txt"))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("sample-literal", result.stdout)
        self.assertIn("sample-word", result.stdout)

    def test_warnings_only_exit_zero_unless_flag(self):
        path = FIXTURES / "warning_only.txt"
        plain = _run("--config", str(EXAMPLE), str(path))
        self.assertEqual(plain.returncode, 0, plain.stderr)
        self.assertIn("sample-regex", plain.stdout)
        strict = _run("--fail-on-warning", "--config", str(EXAMPLE), str(path))
        self.assertEqual(strict.returncode, 1, strict.stderr)

    def test_json_format(self):
        result = _run(
            "--format",
            "json",
            "--config",
            str(EXAMPLE),
            str(FIXTURES / "flagged.txt"),
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(any(item["rule_id"] == "sample-literal" for item in payload))

    def test_missing_config_exits_two(self):
        result = _run("--config", str(ROOT / "config" / "does-not-exist.yaml"), str(FIXTURES))
        self.assertEqual(result.returncode, 2)

    def test_repo_scan_is_clean(self):
        result = _run("--config", str(EXAMPLE), str(ROOT))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("No hits.", result.stdout)


if __name__ == "__main__":
    unittest.main()
