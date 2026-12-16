import argparse
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import dirtree


def make_tree(root):
    (root / "src").mkdir()
    (root / "src" / "app.py").write_text("print('hi')\n", encoding="utf-8")
    (root / "src" / "notes.txt").write_text("x" * 64, encoding="utf-8")
    (root / "node_modules").mkdir()
    (root / "node_modules" / "pkg.js").write_text("1\n", encoding="utf-8")
    (root / "big.log").write_text("y" * 2048, encoding="utf-8")
    (root / "small.txt").write_text("z", encoding="utf-8")


class ParseSizeTest(unittest.TestCase):
    def test_plain_bytes(self):
        self.assertEqual(dirtree.parse_size("12"), 12)

    def test_kilobytes(self):
        self.assertEqual(dirtree.parse_size("2k"), 2048)

    def test_megabytes(self):
        self.assertEqual(dirtree.parse_size("1M"), 1024 * 1024)

    def test_rejects_text(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            dirtree.parse_size("lots")


class ScanTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        make_tree(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def names(self, rows):
        return [row["path"].name for row in rows]

    def test_skips_default_ignores(self):
        rows = dirtree.scan(self.root, 3, 10 * 1024 * 1024, dirtree.DEFAULT_IGNORES)
        self.assertNotIn("node_modules", self.names(rows))

    def test_depth_limit(self):
        rows = dirtree.scan(self.root, 1, 10 * 1024 * 1024, ())
        self.assertNotIn("app.py", self.names(rows))
        self.assertIn("src", self.names(rows))

    def test_max_size_filters(self):
        rows = dirtree.scan(self.root, 2, 1024, ())
        self.assertNotIn("big.log", self.names(rows))

    def test_min_size_filters(self):
        rows = dirtree.scan(self.root, 2, 10 * 1024 * 1024, (), min_size=2)
        self.assertNotIn("small.txt", self.names(rows))


class RenderTest(unittest.TestCase):
    def test_directory_gets_slash(self):
        rows = [{"path": Path("/tmp/pkg"), "level": 0, "size": 0, "kind": "dir"}]
        text = dirtree.render(rows, "demo")
        self.assertIn("|-- pkg/", text)

    def test_size_column_can_be_hidden(self):
        rows = [{"path": Path("/tmp/a.txt"), "level": 0, "size": 1024, "kind": "file"}]
        text = dirtree.render(rows, "demo", show_size=False)
        self.assertNotIn("1.0K", text)


class MainTest(unittest.TestCase):
    def test_missing_directory(self):
        self.assertEqual(dirtree.main(["/definitely/not/here"]), 2)

    def test_bad_depth(self):
        self.assertEqual(dirtree.main([".", "--depth", "0"]), 2)

    def test_happy_path_prints_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "a.txt").write_text("hi\n", encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = dirtree.main([tmp])
            self.assertEqual(code, 0)
            self.assertIn("a.txt", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
