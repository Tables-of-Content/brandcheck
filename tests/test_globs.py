import unittest

from brandcheck.globs import path_ignored


class PathIgnoredTests(unittest.TestCase):
    def test_config_tree(self):
        self.assertTrue(path_ignored("config/example_terms.yaml", ["config/**"]))
        self.assertTrue(path_ignored("config", ["config/**"]))
        self.assertFalse(path_ignored("docs/workflow.md", ["config/**"]))

    def test_star_matches_nested(self):
        self.assertTrue(path_ignored("brandcheck/__pycache__/scan.cpython-313.pyc", ["*.pyc"]))
        self.assertTrue(path_ignored("brandcheck/__pycache__/scan.cpython-313.pyc", ["__pycache__/**"]))

    def test_git_dir(self):
        self.assertTrue(path_ignored(".git/config", [".git/**"]))
        self.assertFalse(path_ignored("docs/workflow.md", [".git/**"]))


if __name__ == "__main__":
    unittest.main()
