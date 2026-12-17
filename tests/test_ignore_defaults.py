import tempfile
import unittest
from pathlib import Path

import dirtree


class DefaultIgnoreTest(unittest.TestCase):
    def test_defaults_are_stable(self):
        self.assertEqual(dirtree.DEFAULT_IGNORES, (".git", "node_modules", "__pycache__"))

    def test_cache_dir_is_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "__pycache__").mkdir()
            (root / "__pycache__" / "mod.pyc").write_text("x", encoding="utf-8")
            rows = dirtree.scan(root, 3, 1024 * 1024, dirtree.DEFAULT_IGNORES)
            self.assertEqual(rows, [])


if __name__ == "__main__":
    unittest.main()
