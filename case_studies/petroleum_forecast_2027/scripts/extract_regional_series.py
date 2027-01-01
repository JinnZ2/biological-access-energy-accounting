"""Extract regional series from the preserved EIA STEO 2026 base workbooks (BAEA-003-A §5-6, BAEA-003-B §2).

Reads evidence/original/eia_steo/*_base.xlsx only. Writes evidence/derived/steo_regional_series.json.
Annual values: day-weighted mean of monthly values (same aggregation as reconstruct_steo_balance.py).
Also records the last month with a published value. For series EIA does not forecast (blank or '-'
after some month), that month is the latest value the vintage publishes. It is not a physical
measurement date: the historical/forecast break is not published in the workbook and is not inferred.

Correction 2026-11-30 (BAEA-003-R1 R08), beside the sentence above, which is kept: the workbook notes do
state the break ("The approximate break between historical and forecast values is shown with historical
data with no shading; estimates and forecasts are shaded gray"; Table 3a says bold and italics). In the
preserved files that formatting does not carry the break: no value cell is italic, and gray shading
covers only the 2026 months from the release month onward and none of 2027. The break therefore stays
unextracted, and the note text is recorded in the output. The month of the latest value is still not
a measurement date.

R07/R08 changes: annual values come from steo_common.annual_mean (exactly twelve distinct months, finite
values; incomplete years recorded as partial periods); expected Saudi and Russia series must be present;
repeated series codes must be identical and are recorded; each sheet title must state million barrels
per day; source checksums are recorded.

Correction 2026-11-30 (BAEA-003-R3 R20), beside the R1 correction above, which is kept: "gray shading covers only
the 2026 months from the release month onward and none of 2027" is wrong. Read through the theme colour, the gray
fill (theme 0, tint about -0.05) runs from the release month to 2027-12 in every vintage, on every sheet inspected
(evidence/derived/inspections/r20_duplicate_row_formatting.json). On 3ctab, 3dtab and 3etab, whose notes name
shading as the marker, the formatting therefore does carry the approximate break. The break is still not
extracted as a date here, and the month of the latest value is still not a measurement date.

R3 R20 change: rows are read with their formatting (steo_common.read_sheet), each sheet's note is mapped to its
declared marker (steo_common.declared_marker), and repeated codes are classified against that marker.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from steo_common import ExtractionError, annual_mean, declared_marker, parse_dates, read_sheet, require_text, select_rows, sha256, value  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
ORIG = ROOT / "evidence/original/eia_steo"
OUT = ROOT / "evidence/derived/steo_regional_series.json"
VINTAGES = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov"]
WANT = {
    "3ctab": {"papr_sa": "Saudi Arabia total liquids production", "papr_rs": "Russia total liquids production"},
    "3dtab": {"copr_sa": "Saudi Arabia crude oil production", "copr_rs": "Russia crude oil production"},
    "3etab": None,  # every consumption row with a code
}

TITLE = {"3ctab": "Table 3c", "3dtab": "Table 3d", "3etab": "Table 3e"}
BREAK_NOTE = "approximate break between historical and forecast"

def dates_of(rows):
    return parse_dates(rows[2][2:], rows[3][2:])

def annual(vals, dates, year):
    a = annual_mean(vals, dates, year)[0]
    return None if a is None else round(a, 4)

def sheet_rows(rows, sh, want, source_file=None, formats=None):
    """Checked rows for one sheet: title, unit, dates, expected and duplicate series (R08; R3 R20)."""
    title = require_text(rows, TITLE[sh], sh, max_rows=2)
    if "(million barrels per day)" not in title:
        raise ExtractionError(f"{sh}: title does not state million barrels per day: {title!r}")
    d = dates_of(rows)
    width = len(d)
    while width and d[width - 1] is None:
        width -= 1
    d = d[:width]
    codes = set(want) if want is not None else {r[0] for r in rows if isinstance(r[0], str) and r[0].startswith("patc_")}
    if want is None and not codes:
        raise ExtractionError(f"{sh}: no consumption series found")
    note = require_text(rows, BREAK_NOTE, sh)
    chosen, dups = select_rows(rows, codes, sh, width, source_file, formats=formats, marker=declared_marker(note))
    return title, d, chosen, dups, note

def main():
    out = {"source_dir": "evidence/original/eia_steo", "aggregation": "day-weighted mean of monthly values",
           "note": "A null annual value means at least one month in that year is blank or '-' in the workbook (EIA does not publish that series for that year).",
           "annual_rule": "annual value only for a calendar year with exactly twelve distinct months, each with a finite value; otherwise null and the months present are listed under partial_periods (BAEA-003-R1 R07)",
           "historical_forecast_break": "Stated in each sheet's note (recorded per vintage below) but not carried by the cell formatting of the preserved files; not extracted and not inferred (BAEA-003-R1 R08).",
           "historical_forecast_break_correction_2026-11-30_BAEA-003-R3": "The sentence above is kept as written in R1. It is wrong for shading: the gray fill runs from the release month to 2027-12 in every vintage, and on 3ctab, 3dtab and 3etab the notes name shading as the marker, so the formatting carries the approximate break there (evidence/derived/inspections/r20_duplicate_row_formatting.json). The break is still not extracted as a date. Repeated series are now compared on the declared marker (R3 R20).",
           "extraction_by_vintage": {}, "vintages": {}}
    for v in VINTAGES:
        import openpyxl  # extraction-only dependency, pinned in requirements-extract.txt
        wb = openpyxl.load_workbook(ORIG / f"{v}26_base.xlsx", read_only=True, data_only=True)
        vo, meta = {}, {"source_sha256": sha256(ORIG / f"{v}26_base.xlsx"), "sheets": {}}
        for sh, want in WANT.items():
            rows, formats = read_sheet(wb[sh])
            title, d, chosen, dups, note = sheet_rows(rows, sh, want, f"evidence/original/eia_steo/{v}26_base.xlsx", formats)
            meta["sheets"][sh] = {"title": title, "duplicate_series_rows": dups, "historical_forecast_break_note": note,
                                  "declared_break_marker": declared_marker(note),
                                  "date_columns": f"{d[0][0]}-{d[0][1]:02d} to {d[-1][0]}-{d[-1][1]:02d}"}
            for code in sorted(chosen, key=lambda c: rows.index(chosen[c])):
                r = chosen[code]; label = r[1]
                if code in vo:
                    raise ExtractionError(f"{sh}: series {code} already taken from {vo[code]['sheet']}")
                vals = list(r[2:2 + len(d)])
                for i, x in enumerate(vals):
                    value(x, f"{v}26 {sh} {code} col {i}")
                monthly = None
                if want is not None:  # Saudi and Russia: keep 2026 monthly values for the revision trace
                    monthly = {f"{d[i][0]}-{d[i][1]:02d}": (round(x, 4) if isinstance(x, (int, float)) else None)
                               for i, x in enumerate(vals) if d[i] and d[i][0] == 2026}
                pub = [d[i] for i, x in enumerate(vals) if d[i] and isinstance(x, (int, float))]
                vo[code] = {"sheet": sh, "label": (want or {}).get(code, str(label).strip()),
                            "annual": {str(y): annual(vals, d, y) for y in (2025, 2026, 2027)},
                            "partial_periods": [p for y in (2025, 2026, 2027) if (p := annual_mean(vals, d, y, f"{v}26 {code}")[1])],
                            "last_month_with_value": f"{pub[-1][0]}-{pub[-1][1]:02d}" if pub else None}
                if monthly is not None:
                    vo[code]["monthly_2026"] = monthly
        out["vintages"][v + "26"] = vo
        out["extraction_by_vintage"][v + "26"] = meta
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(f"{len(out['vintages'])} vintages -> {OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
