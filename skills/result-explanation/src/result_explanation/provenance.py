"""Trace model numbers (constraint RHS, variable bounds) back to input Excel
cells, so the explanation can say WHERE a limiting number came from.

Strategy: index every 'distinctive' numeric cell in the input workbooks by its
rounded value, remembering file / sheet / cell / row-label / column-header.
0, 1 and -1 are skipped (far too common to be meaningful provenance). A value
matching more than MAX_LOCS cells is reported as ambiguous.
"""

from __future__ import annotations

import logging
from pathlib import Path

from openpyxl import load_workbook

log = logging.getLogger(__name__)

MAX_LOCS_PER_VALUE = 6
SKIP_VALUES = {0.0, 1.0, -1.0}


def _key(value: float) -> float:
    return round(float(value), 9)


def build_value_index(
    excel_paths: list[Path], max_cells: int = 500_000
) -> dict[float, list[dict]]:
    index: dict[float, list[dict]] = {}
    cells_seen = 0
    for path in excel_paths:
        wb = load_workbook(path, read_only=True, data_only=True)
        try:
            for ws in wb.worksheets:
                headers: dict[int, str] = {}
                first_row = True
                row_idx = 0
                for row in ws.iter_rows(values_only=True):
                    row_idx += 1
                    if first_row:
                        headers = {
                            i: str(c) for i, c in enumerate(row)
                            if isinstance(c, str)
                        }
                        first_row = False
                        continue
                    row_label = next(
                        (c for c in row if isinstance(c, str)), None
                    )
                    for i, c in enumerate(row):
                        if not isinstance(c, (int, float)) or isinstance(c, bool):
                            continue
                        cells_seen += 1
                        if cells_seen > max_cells:
                            log.warning(
                                "provenance index stopped at %d cells", max_cells
                            )
                            return index
                        if float(c) in SKIP_VALUES:
                            continue
                        locs = index.setdefault(_key(c), [])
                        if len(locs) <= MAX_LOCS_PER_VALUE:
                            locs.append({
                                "file": path.name,
                                "sheet": ws.title,
                                "cell": f"{_col_letter(i + 1)}{row_idx}",
                                "row_label": row_label,
                                "col_header": headers.get(i),
                            })
        finally:
            wb.close()
    return index


def _col_letter(n: int) -> str:
    letters = ""
    while n > 0:
        n, rem = divmod(n - 1, 26)
        letters = chr(65 + rem) + letters
    return letters


def trace(value: float, index: dict[float, list[dict]]) -> dict:
    """Look up a model number in the input index -> {found, ambiguous, cells}."""
    locs = index.get(_key(value), [])
    if not locs:
        return {"found": False, "cells": []}
    return {
        "found": True,
        "ambiguous": len(locs) > MAX_LOCS_PER_VALUE,
        "cells": locs[:3],
    }
