import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from repopulse.cli import main
from repopulse.formatter import format_yaml


class YamlTests(unittest.TestCase):
    def test_nested_values_keep_their_types(self):
        payload = {"files": [{"name": "001", "sizes": [42, 0.5, 1e-8]}], "ok": True, "error": None}
        self.assertEqual(
            format_yaml(payload),
            '"files":\n'
            '  -\n'
            '    "name": "001"\n'
            '    "sizes":\n'
            '      - 42\n'
            '      - 0.5\n'
            '      - 1.0e-08\n'
            '"ok": true\n'
            '"error": null',
        )
        self.assertEqual(format_yaml([{}, [], False, "yes", ""]), '- {}\n- []\n- false\n- "yes"\n- ""')

    def test_special_characters_stay_inside_quoted_strings(self):
        payload = {'a: #1': 'café "test"\nC:\\src\t# note\u2028next'}
        self.assertEqual(format_yaml(payload), r'"a: #1": "café \"test\"\nC:\\src\t# note\u2028next"')

    def test_scan_writes_yaml_to_file_and_audit_prints_one_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            root.mkdir()
            (root / "hello.py").write_text("x = 1\n", encoding="utf-8")
            output = Path(tmp) / "scan.yaml"
            with redirect_stdout(io.StringIO()) as buffer:
                self.assertEqual(main(["scan", str(root), "-f", "yaml", "-o", str(output)]), 0)
                self.assertEqual(buffer.getvalue(), "")
                self.assertEqual(main(["audit", str(root), "--format", "yaml"]), 0)
            self.assertIn('"totals":\n', output.read_text(encoding="utf-8"))
            self.assertIn('"summary":\n  "files_scanned": 1', buffer.getvalue())
            self.assertEqual(buffer.getvalue().count('"health_score":'), 1)
