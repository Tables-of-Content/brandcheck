import unittest
from pathlib import Path

from brandcheck.config import Config, Rule, load_config
from brandcheck.scan import compile_rules, scan_file, scan_paths

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / "fixtures"
EXAMPLE = ROOT / "config" / "example_terms.yaml"


def _config_no_ignore() -> Config:
    loaded = load_config(EXAMPLE)
    return Config(
        rules=loaded.rules,
        ignore=(),
        extensions=loaded.extensions,
        source=loaded.source,
    )


class LoadConfigTests(unittest.TestCase):
    def test_example_config_loads(self):
        config = load_config(EXAMPLE)
        self.assertEqual({rule.id for rule in config.rules}, {
            "sample-literal",
            "sample-word",
            "sample-regex",
        })
        self.assertIn("config/**", config.ignore)

    def test_missing_pattern_raises(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as handle:
            handle.write("rules:\n  - id: broken\n")
            path = Path(handle.name)
        self.addCleanup(path.unlink)
        with self.assertRaises(ValueError):
            load_config(path)


class ScanTests(unittest.TestCase):
    def test_clean_fixture_has_no_hits(self):
        compiled = compile_rules(_config_no_ignore().rules)
        hits = scan_file(FIXTURES / "clean.txt", compiled)
        self.assertEqual(hits, [])

    def test_flagged_fixture_hits(self):
        compiled = compile_rules(_config_no_ignore().rules)
        hits = scan_file(FIXTURES / "flagged.txt", compiled)
        by_rule = {}
        for hit in hits:
            by_rule.setdefault(hit.rule_id, []).append(hit)
        self.assertEqual(len(by_rule["sample-literal"]), 1)
        self.assertEqual(by_rule["sample-literal"][0].line, 1)
        self.assertEqual(by_rule["sample-literal"][0].column, 16)
        self.assertEqual(len(by_rule["sample-word"]), 2)
        self.assertEqual(by_rule["sample-word"][0].line, 2)
        self.assertEqual(by_rule["sample-regex"][0].severity, "warning")
        self.assertEqual(by_rule["sample-regex"][0].line, 3)

    def test_word_match_skips_substring(self):
        compiled = compile_rules(_config_no_ignore().rules)
        hits = scan_file(FIXTURES / "clean.txt", compiled)
        self.assertFalse(any(hit.rule_id == "sample-word" for hit in hits))

    def test_directory_scan_respects_ignore(self):
        config = load_config(EXAMPLE)
        hits = scan_paths([ROOT], config)
        self.assertEqual(hits, [])
        # Scanning the fixtures folder itself still reads those files, because
        # the ignore pattern is relative to the path the user asked to walk.
        direct = scan_paths([FIXTURES], config)
        self.assertTrue(any(hit.rule_id == "sample-literal" for hit in direct))

    def test_directory_scan_without_ignore_finds_fixture(self):
        hits = scan_paths([FIXTURES], _config_no_ignore())
        self.assertTrue(any(hit.rule_id == "sample-literal" for hit in hits))


if __name__ == "__main__":
    unittest.main()
