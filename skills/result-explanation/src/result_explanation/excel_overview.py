"""Excel sheet extractor: a capped structural overview of each workbook
(sheet names, dimensions, headers) so the summarizer knows what data exists
without ever opening the files."""

from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

MAX_HEADERS = 12
MAX_SHEETS = 20


def workbook_overview(excel_paths: list[Path]) -> list[dict]:
    overview: list[dict] = []
    for path in excel_paths:
        wb = load_workbook(path, read_only=True, data_only=True)
        try:
            sheets = []
            for ws in wb.worksheets[:MAX_SHEETS]:
                headers: list[str] = []
                for row in ws.iter_rows(max_row=1, values_only=True):
                    headers = [str(c) for c in row if isinstance(c, str)][:MAX_HEADERS]
                sheets.append({
                    "sheet": ws.title,
                    "rows": ws.max_row,
                    "cols": ws.max_column,
                    "headers": headers,
                })
            if len(wb.worksheets) > MAX_SHEETS:
                sheets.append({"sheet": f"… {len(wb.worksheets) - MAX_SHEETS} more sheets"})
            overview.append({"file": path.name, "sheets": sheets})
        finally:
            wb.close()
    return overview
