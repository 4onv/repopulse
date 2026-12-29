"""Output formatting helpers for terminal tables, Markdown, HTML, CSV, and JSON."""

from __future__ import annotations

import csv
import html
import io
import json
from typing import Any, Sequence


def format_bytes(size_bytes: int) -> str:
    """Format a byte count into a human-readable string."""
    units = ("B", "KB", "MB", "GB", "TB")
    value = float(size_bytes)
    unit_index = 0

    while value >=  1024 and unit_index < len(units) - 1:
        value /= 1024.0
        unit_index += 1

    if unit_index == 0:
        return f"{int(value)} B"
    return f"{value:.2f} {units[unit_index]}"


def format_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    """Render an aligned plain-text ASCII table."""
    str_headers = [str(h) for h in headers]
    str_rows = [[str(cell) for cell in row] for row in rows]

    widths = [len(h) for h in str_headers]
    for row in str_rows:
        for idx, cell in enumerate(row):
            if idx < len(widths):
                widths[idx] = max(widths[idx], len(cell))

    def _render_line(cells: Sequence[str]) -> str:
        return " | ".join(cell.ljust(widths[idx]) for idx, cell in enumerate(cells))

    separator = "-+-".join("-" * w for w in widths)
    lines = [_render_line(str_headers), separator]
    lines.extend(_render_line(row) for row in str_rows)
    return "\n".join(lines)


def format_markdown_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    """Render a GitHub-Flavored Markdown table."""
    header_line = "| " + " | ".join(str(h).replace("|", r"\|") for h in headers) + " |"
    divider_line = "| " + " | ".join("---" for _ in headers) + " |"
    body_lines = [
        "| " + " | ".join(str(cell).replace("|", r"\|") for cell in row) + " |"
        for row in rows
    ]
    return "\n".join([header_line, divider_line, *body_lines])


def format_html_table(title: str, headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    """Render a captioned table with repository data treated as text."""
    headings = "".join(f'<th scope="col">{html.escape(str(h))}</th>' for h in headers)
    lines = [
        "<table>",
        f"<caption>{html.escape(title)}</caption>",
        f"<thead><tr>{headings}</tr></thead>",
        "<tbody>",
    ]
    for row in rows:
        cells = "".join(f"<td>{html.escape(str(cell))}</td>" for cell in row)
        lines.append(f"<tr>{cells}</tr>")
    lines.extend(["</tbody>", "</table>"])
    return "\n".join(lines)


def format_html_report(title: str, tables: Sequence[str], note: str = "") -> str:
    """Wrap tables from format_html_table in one standalone document."""
    heading = html.escape(title)
    content = "\n".join(f'<div class="scroll">{table}</div>' for table in tables)
    footer = f"<p>{html.escape(note)}</p>" if note else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{heading}</title>
<style>
body {{ max-width: 60rem; margin: 2rem auto; padding: 0 1rem; color: #172b40; font: 1rem/1.5 system-ui, sans-serif; }}
.scroll {{ overflow-x: auto; margin-bottom: 1.5rem; }}
table {{ border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; }}
caption {{ text-align: left; font-weight: bold; color: #12645f; padding-bottom: .5rem; }}
th, td {{ text-align: left; padding: .5rem .75rem; border-bottom: 1px solid #d7e1e4; }}
th {{ background: #eaf3f3; }}
</style>
</head>
<body>
<h1>{heading}</h1>
{content}
{footer}
</body>
</html>"""


def format_csv(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    """Render tabular data as CSV text."""
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(map(str, headers))
    writer.writerows(map(str, row) for row in rows)
    return output.getvalue().removesuffix("\n")


def format_json(payload: Any) -> str:
    """Serialize structured report output as pretty-printed JSON."""
    return json.dumps(payload, indent=2, ensure_ascii=False)
