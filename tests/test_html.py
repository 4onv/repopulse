import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from repopulse import formatter
from repopulse.cli import main


class HtmlTests(unittest.TestCase):
    def test_table_escapes_all_inputs(self):
        table = formatter.format_html_table(
            "A & B", ["<path>", "Count"], [['<script>"x"</script>', 3]]
        )
        self.assertIn("<caption>A &amp; B</caption>", table)
        self.assertIn("&lt;path&gt;", table)
        self.assertIn("<td>&lt;script&gt;&quot;x&quot;&lt;/script&gt;</td>", table)
        self.assertIn("<td>3</td>", table)
        self.assertNotIn("<script>", table)

    def test_scan_writes_one_document_even_without_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "report.html"
            self.assertEqual(main(["scan", tmp, "-f", "html", "-o", str(report)]), 0)
            html = report.read_text(encoding="utf-8")
        self.assertTrue(html.startswith("<!doctype html>"))
        self.assertIn("<thead>", html)
        self.assertIn("Language", html)
        self.assertIn("<tbody>", html)
        self.assertIn("0 files", html)
        self.assertTrue(html.rstrip().endswith("</html>"))

    def test_strict_audit_keeps_redacted_findings_in_same_document(self):
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(out):
            (Path(tmp) / "a&b.py").write_text('api_key = "supersecretvalue123"\n', encoding="utf-8")
            self.assertEqual(main(["audit", tmp, "--format", "html", "--strict"]), 1)
        html = out.getvalue()
        self.assertEqual(html.count("<!doctype html>"), 1)
        self.assertEqual(html.count("</html>"), 1)
        self.assertEqual(html.count("</table>"), 2)
        self.assertIn("Health Score", html)
        self.assertIn("a&amp;b.py", html)
        self.assertNotIn("supersecretvalue123", html)
        self.assertIn("Strict audit failed", html)
        self.assertLess(html.index("Strict audit failed"), html.index("</body>"))
