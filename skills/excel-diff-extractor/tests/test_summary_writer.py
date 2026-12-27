"""Behaviour tests for the bilingual Markdown summary renderer."""

import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from summary_writer import (  # noqa: E402
    render_folder_markdown,
    render_markdown,
    render_single_markdown,
)


def _single(summary: dict, sheets=None, diff_file=None) -> dict:
    payload = {
        "summary": {
            "expected_path": "baseline/orders.xlsx",
            "actual_path": "output/orders.xlsx",
            **summary,
        },
        "sheets": sheets or [],
    }
    if diff_file:
        payload["diff_file"] = diff_file
    return payload


def _folder(**overrides) -> dict:
    payload = {
        "mode": "folder",
        "expected_dir": "baseline",
        "actual_dir": "output",
        "files_compared": 0,
        "files_identical": 0,
        "files_with_diffs": 0,
        "files_with_errors": 0,
        "only_in_expected": [],
        "only_in_actual": [],
        "results": [],
    }
    payload.update(overrides)
    return payload


def test_identical_pair_reports_identical_status_without_diff_pointer():
    payload = _single(
        {"is_identical": True, "total_cell_differences": 0, "sheet_count": 1, "tolerance": 1e-6},
        sheets=[
            {
                "sheet_name": "Orders",
                "expected_shape": [2, 2],
                "actual_shape": [2, 2],
                "cell_difference_count": 0,
            }
        ],
    )

    text = render_markdown(payload)

    assert "- **Status / ステータス:** ✓ Identical / 一致" in text
    assert "### Sheet: `Orders`\n- ✓ Identical / 一致" in text
    assert "Highlighted diff" not in text


def test_differences_list_excel_rows_count_and_omitted_tail():
    payload = _single(
        {"is_identical": False, "total_cell_differences": 3, "sheet_count": 1, "tolerance": 1e-6},
        sheets=[
            {
                "sheet_name": "Orders",
                "expected_shape": [100, 5],
                "actual_shape": [100, 5],
                "cell_difference_count": 3,
                "cell_differences_shown": [
                    {"excel_row": 4, "row": 3, "column": "Price", "expected_value": 100.0, "actual_value": 105.0},
                    {"excel_row": 7, "row": 6, "column": "Qty", "expected_value": 3, "actual_value": 4},
                ],
                "cell_differences_omitted": 1,
            }
        ],
        diff_file="/tmp/out/orders_diff.xlsx",
    )

    text = render_single_markdown(payload)

    assert "- **Status / ステータス:** ✗ Differences found / 差分あり (3 cell diff(s) / セル差分)" in text
    assert "- Cell differences / セル差分: **3** (showing first 2)" in text
    assert "  - Row 4, Col `Price` | expected: `100.0` | actual: `105.0`" in text
    assert "  - Row 7, Col `Qty` | expected: `3` | actual: `4`" in text
    assert "  - *(... and 1 more / 他 1 件)*" in text
    # the row number quoted is the Excel row, not the zero-based row
    assert "Row 3," not in text
    assert "📄 Highlighted diff / 差分ハイライト: `orders_diff.xlsx`" in text


def test_read_errors_show_in_status_and_sheet_block():
    payload = _single(
        {"read_error": "file is locked"},
        sheets=[{"sheet_name": "Orders", "read_error": "bad xml part"}],
    )

    text = render_single_markdown(payload)

    assert "- **Status / ステータス:** ⚠ Read error / 読み込みエラー: file is locked" in text
    assert "- ⚠ Read error / 読み込みエラー: bad xml part" in text
    assert "Identical" not in text


def test_one_sided_sheets_and_shape_mismatch_are_labelled():
    payload = _single(
        {"is_identical": False, "total_cell_differences": 0},
        sheets=[
            {"sheet_name": "Summary", "missing_in_actual": True},
            {"sheet_name": "Extra", "missing_in_expected": True},
            {
                "sheet_name": "Data",
                "expected_shape": [3, 4],
                "actual_shape": [3, 5],
                "cell_difference_count": 0,
            },
        ],
    )

    text = render_single_markdown(payload)

    assert "- **Only in expected / 期待値のみ存在** — sheet not present in actual file" in text
    assert "- **Only in actual / 実データのみ存在** — sheet not present in expected file" in text
    assert "- Shape / サイズ: expected `[3, 4]` vs actual `[3, 5]`" in text
    # a sheet whose shape differs must not be reported as identical
    assert "- ✓ Identical / 一致" not in text


def test_zero_differences_without_identical_flag_is_reported_as_differences():
    # Pinned as the owner decided: with no is_identical flag, a pair with zero
    # cell differences is still labelled "Differences found" (0 cell diff(s)).
    payload = _single({"total_cell_differences": 0})

    text = render_single_markdown(payload)

    assert "- **Status / ステータス:** ✗ Differences found / 差分あり (0 cell diff(s) / セル差分)" in text


def test_folder_summary_counts_one_sided_files_and_drill_down():
    payload = _folder(
        files_compared=2,
        files_identical=1,
        files_with_diffs=1,
        only_in_expected=["x.xlsx"],
        results=[
            {
                "file_name": "a.xlsx",
                "result": {"summary": {"is_identical": True, "total_cell_differences": 0}, "sheets": []},
            },
            {
                "file_name": "b.xlsx",
                "result": {
                    "summary": {"is_identical": False, "total_cell_differences": 4},
                    "sheets": [
                        {
                            "sheet_name": "Orders",
                            "cell_difference_count": 4,
                            "cell_differences_shown": [
                                {"excel_row": 2, "column": "Price", "expected_value": 1, "actual_value": 2}
                            ],
                            "cell_differences_omitted": 3,
                        }
                    ],
                },
            },
        ],
    )

    text = render_folder_markdown(payload)

    assert (
        "- **Status / ステータス:** ✗ Differences found / 差分あり "
        "(1 file(s) with cell diffs / セル差分あり; 1 only in expected / 期待値のみ)"
    ) in text
    assert "| 1 | `a.xlsx` | ✓ Identical / 一致 | 0 |" in text
    assert "| 2 | `b.xlsx` | ✗ Differs / 差分あり | 4 |" in text
    assert "- Only in expected / 期待値のみ: **1**" in text
    assert "- `x.xlsx`" in text
    # only the file with differences gets a per-file drill-down
    assert "### `b.xlsx`" in text
    assert "### `a.xlsx`" not in text
    assert "  - Row 2, Col `Price` | expected: `1` | actual: `2`" in text


def test_folder_read_error_outranks_differences():
    payload = _folder(
        files_compared=2,
        files_identical=0,
        files_with_diffs=1,
        files_with_errors=1,
        results=[
            {
                "file_name": "b.xlsx",
                "result": {"summary": {"is_identical": False, "total_cell_differences": 2}, "sheets": []},
            },
            {
                "file_name": "c.xlsx",
                "result": {"summary": {"read_error": "corrupt zip"}, "sheets": []},
            },
        ],
    )

    text = render_folder_markdown(payload)

    assert "- **Status / ステータス:** ⚠ Read errors / 読み込みエラー: 1" in text
    assert "| 2 | `c.xlsx` | ⚠ corrupt zip | - |" in text
    assert "### `c.xlsx`" in text


def test_folder_all_identical_reports_pair_count():
    payload = _folder(
        files_compared=2,
        files_identical=2,
        results=[
            {
                "file_name": "a.xlsx",
                "result": {"summary": {"is_identical": True, "total_cell_differences": 0}, "sheets": []},
            },
            {
                "file_name": "b.xlsx",
                "result": {"summary": {"is_identical": True, "total_cell_differences": 0}, "sheets": []},
            },
        ],
    )

    text = render_markdown(payload)

    assert (
        "- **Status / ステータス:** ✓ All paired files identical / 対応ファイルはすべて一致 (2/2)"
    ) in text
    assert "## Details per file" not in text
