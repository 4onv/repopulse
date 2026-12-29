import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from repopulse.analyzer import DuplicateGroup, _quick_digest
from repopulse.cli import main


class WastedBytesTest(unittest.TestCase):
    def test_only_extra_copies_count_as_waste(self):
        for count, expected in [(2, 600), (3, 1200)]:
            with self.subTest(count=count):
                group = DuplicateGroup("abc", 600, [f"{i}.txt" for i in range(count)])
                self.assertEqual(group.wasted_bytes, expected)
                self.assertEqual(group.to_dict()["wasted_bytes"], expected)

    def test_duplicates_command_reports_bytes_and_formatted_sizes(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("one.txt", "two.txt", "three.txt"):
                (Path(tmp) / name).write_bytes(b"x" * 600)

            for fmt in ("table", "markdown", "csv", "json", "yaml"):
                with self.subTest(fmt=fmt):
                    output = io.StringIO()
                    with redirect_stdout(output):
                        code = main(["duplicates", tmp, "--format", fmt])
                    self.assertEqual(code, 0)
                    text = output.getvalue()
                    if fmt == "json":
                        self.assertEqual(json.loads(text)[0]["wasted_bytes"], 1200)
                    elif fmt == "yaml":
                        self.assertIn('"wasted_bytes": 1200', text)
                    elif fmt == "csv":
                        row = next(csv.DictReader(io.StringIO(text)))
                        self.assertEqual(row["Size"], "600 B")
                        self.assertEqual(row["Wasted"], "1.17 KB")
                    else:
                        self.assertIn("Wasted", text)
                        self.assertIn("1.17 KB", text)


class QuickDigestTest(unittest.TestCase):
    def test_files_sharing_a_long_header_have_different_digests(self):
        header = b"# Copyright (c) 2026 Example\n" * 20
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "a.py"
            second = Path(tmp) / "b.py"
            first.write_bytes(header + b"VALUE = 1\n")
            second.write_bytes(header + b"VALUE = 2\n")
            self.assertNotEqual(_quick_digest(first), _quick_digest(second))

    def test_identical_files_have_the_same_digest(self):
        content = b"x" * 20000
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "a.bin"
            second = Path(tmp) / "b.bin"
            first.write_bytes(content)
            second.write_bytes(content)
            self.assertEqual(_quick_digest(first), _quick_digest(second))


if __name__ == "__main__":
    unittest.main()
