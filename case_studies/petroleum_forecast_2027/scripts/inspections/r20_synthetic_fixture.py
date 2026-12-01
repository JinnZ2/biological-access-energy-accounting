"""BAEA-003-R3 R20 synthetic known-answer fixture (read-only check of the R2 implementation).

Builds a temporary workbook with one sheet holding the series code `syn_dup` twice. The two rows have
identical values, description, section heading and footnote markers. They differ only in which months
carry the gray estimate/forecast fill named in EIA's sheet notes. Row 6 is gray from 2026-11, and row 10 is
gray from 2026-07, so the two rows place the historical/forecast break four months apart.

Known answer: the two rows do not have the same temporal classification for 2026-07 to 2026-10.
The workbook is read the way the extraction scripts read it (openpyxl read_only, data_only) and passed
to steo_common.select_rows. The script prints the classification it returns.
Exit 0 if that classification is VERIFIED_DUPLICATE, meaning the difference was not detected (R20 holds),
and exit 1 otherwise. Requires openpyxl.

Note 2026-11-30 (BAEA-003-R3, Perplexity Computer): this script checks the implementation at 59238d5, where
select_rows took no formatting. It was run against that commit before the R3 correction (exit 0, R20 holds) and
is kept as that record. It is not a test of the corrected code: run now, select_rows raises ExtractionError with
NUMERICALLY_IDENTICAL_FORMATTING_NOT_COMPARED, because the call passes no formatting and no marker. The corrected
behaviour is covered by tests/test_r3_regressions.py (SelectRowsFixtures, WorkbookFixtures).
"""
import pathlib, sys, tempfile
import openpyxl
from openpyxl.styles import PatternFill, Color

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import steo_common as sc  # noqa: E402

GRAY = PatternFill(fill_type="solid", fgColor=Color(theme=0, tint=-0.0499893185216834))
WHITE = PatternFill(fill_type="solid", fgColor=Color(theme=0, tint=0.0))
N = 72  # 2022-01 .. 2027-12


def build(path):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "syntab"
    ws.cell(1, 2, "Synthetic table (million barrels per day)")
    ws.cell(5, 2, "Synthetic section")
    ws.cell(9, 2, "Synthetic section")
    for row, gray_from in ((6, 58), (10, 54)):  # index 58 = 2026-11, 54 = 2026-07
        ws.cell(row, 1, "syn_dup"); ws.cell(row, 2, "Synthetic total")
        for i in range(N):
            c = ws.cell(row, 3 + i, 100.0 + i)
            c.fill = GRAY if i >= gray_from else WHITE
    ws.cell(20, 1, "The approximate break between historical and forecast values is shown with historical data with no shading; estimates and forecasts are shaded gray.")
    wb.save(path)


def main():
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t) / "synthetic.xlsx"; build(p)
        ws = openpyxl.load_workbook(p, read_only=True, data_only=True)["syntab"]
        rows = [list(r) for r in ws.iter_rows(values_only=True)]
        _, dups = sc.select_rows(rows, {"syn_dup"}, "syntab", N, "synthetic.xlsx")
        cls = dups["syn_dup"]["classification"]
        print(f"known answer: temporal classification differs for 2026-07..2026-10; select_rows classification: {cls}")
        sys.exit(0 if cls == "VERIFIED_DUPLICATE" else 1)


if __name__ == "__main__":
    main()
