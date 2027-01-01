"""Reconstruct EIA STEO Table 3a world liquids balance from the preserved base workbooks.

Reads only files under evidence/original/eia_steo/. Writes evidence/derived/steo_table3a_reconstruction.json.
No assumption of the forecast is modified. Annual values are day-weighted means of monthly values,
which is the aggregation that reproduces the published annual figures (checked in the known-answer test).

BAEA-003-R1 (2026-11-30): annual values now come from steo_common.annual_mean, which requires exactly
twelve distinct months with finite values and records incomplete years separately as partial periods.
Expected series must all be present; a repeated series code is accepted only if the repeated rows are
identical, and the repeat is recorded in the output. Each selected row must sit under a section header
stating million barrels per day. Source and dependency checksums are written to the output.

BAEA-003-R3 R20 (2026-11-30): rows are read with their formatting, the 3atab note is mapped to its declared
break marker (bold and italics), and repeated series are classified against that marker. The 3atab note's
convention is not carried by the formatting of the preserved files (no italic value cell; series rows bold in
every month), so the comparison shows only that both occurrences are formatted alike, not where the break falls.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from steo_common import ExtractionError, annual_mean, declared_marker, parse_dates, read_sheet, require_text, select_rows, sha256, value  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
ORIG = ROOT / "evidence/original/eia_steo"
OUT = ROOT / "evidence/derived/steo_table3a_reconstruction.json"
VINTAGES = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov"]
SERIES = {
    "papr_world": "World production, total liquids (million b/d)",
    "copr_world": "World production, crude oil (million b/d)",
    "world_nc": "World production, other liquids (million b/d)",
    "patc_world": "World consumption (million b/d)",
    "patc_oecd": "OECD consumption, product supplied (million b/d)",
    "patc_non_oecd": "Non-OECD consumption, apparent consumption (million b/d)",
    "t3_stchange_world": "World inventory net withdrawals (million b/d; negative = build)",
    "t3_stchange_us": "U.S. inventory net withdrawals (million b/d)",
    "t3_stchange_ooecd": "Other OECD inventory net withdrawals (million b/d)",
    "t3_stchange_noecd": "Other inventory draws and balance (million b/d)",
}

UNIT = "(million barrels per day)"

def check_rows(rows, dates, data, sheet="3atab"):
    """Structure, units and finiteness checks on rows already read from a workbook (R08)."""
    if rows[0][1] is None or "Table 3a" not in str(rows[0][1]):
        raise ExtractionError(f"{sheet}: title row is not Table 3a")
    if not any(dates):
        raise ExtractionError(f"{sheet}: no date columns")
    section = None
    units = {}
    for r in rows:
        if r[0] is None and isinstance(r[1], str) and "(million barrels" in r[1]:
            section = r[1].strip()
        if r[0] in data and r[0] not in units:
            if section is None or UNIT not in section:
                raise ExtractionError(f"{sheet}: series {r[0]} is not under a '{UNIT}' section (found {section!r})")
            units[r[0]] = section
    for k, vals in data.items():
        for i, x in enumerate(vals):
            if dates[i] is None:
                raise ExtractionError(f"{sheet}: value column without a date")
            v = value(x, f"{sheet} {k} {dates[i]}")
            if v is None:
                raise ExtractionError(f"{sheet}: series {k} has no value for {dates[i][0]}-{dates[i][1]:02d}")
    return units

def read(path):
    import openpyxl  # extraction-only dependency, pinned in requirements-extract.txt
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True)["3atab"]
    rows, formats = read_sheet(ws)
    dates = parse_dates(rows[2][2:], rows[3][2:])
    width = len(dates)
    while width and dates[width - 1] is None:
        width -= 1
    dates = dates[:width]
    note = require_text(rows, "approximate break between historical and forecast", "3atab")
    chosen, dups = select_rows(rows, set(SERIES), "3atab", width, "evidence/original/eia_steo/" + pathlib.Path(path).name,
                               formats=formats, marker=declared_marker(note))
    data = {k: list(r[2:2 + width]) for k, r in chosen.items()}
    units = check_rows(rows, dates, data)
    read.last = {"duplicate_series_rows": dups, "units": units, "break_note": note, "declared_break_marker": declared_marker(note)}
    return rows[3][0], dates, data

def annual(vals, dates, year):
    """Complete-year day-weighted mean or None (see steo_common.annual_mean)."""
    return annual_mean(vals, dates, year)[0]

def dependency_record():
    req = (ROOT.parents[1] / "requirements-extract.txt").read_text().split()
    return {"declared_extraction_dependencies": [r for r in req if not r.startswith("#") and "==" in r],
            "build_environment": "evidence/derived/BUILD_ENVIRONMENT.json"}

def main():
    out = {"source_dir": "evidence/original/eia_steo", "aggregation": "day-weighted mean of monthly values",
           "annual_rule": "annual value only for a calendar year with exactly twelve distinct months, each with a finite value; otherwise null with a partial_periods entry (BAEA-003-R1 R07)",
           "series": SERIES, "extraction": dependency_record(), "vintages": {}}
    for v in VINTAGES:
        f = ORIG / f"{v}26_base.xlsx"
        fd, dates, data = read(f)
        ident = max(abs((data["patc_world"][i] - data["papr_world"][i]) - data["t3_stchange_world"][i]) for i in range(len(dates)))
        comp = max(abs(data["t3_stchange_world"][i] - data["t3_stchange_us"][i] - data["t3_stchange_ooecd"][i] - data["t3_stchange_noecd"][i]) for i in range(len(dates)))
        ann, partial = {}, []
        for k in SERIES:
            ann[k] = {}
            for yr in (2025, 2026, 2027):
                a, p = annual_mean(data[k], dates, yr, f"{v}26 {k}")
                ann[k][str(yr)] = None if a is None else round(a, 4)
                if p:
                    partial.append(dict(series=k, **p))
        s27, n27 = ann["t3_stchange_world"]["2027"], ann["t3_stchange_noecd"]["2027"]
        out["vintages"][v + "26"] = {
            "file": f.name, "source_sha256": sha256(f), "forecast_date_in_file": fd,
            "date_columns": f"{dates[0][0]}-{dates[0][1]:02d} to {dates[-1][0]}-{dates[-1][1]:02d} ({len(dates)} months)",
            "duplicate_series_rows": read.last["duplicate_series_rows"],
            "historical_forecast_break_note": read.last["break_note"],
            "declared_break_marker": read.last["declared_break_marker"],
            "units_section_by_series": read.last["units"],
            "partial_periods": partial,
            "max_abs_identity_residual_consumption_minus_production_vs_net_withdrawals": ident,
            "max_abs_component_residual_world_vs_sum_of_regions": comp,
            "annual": ann,
            "derived_2027_share_of_world_build_in_other_inventory_draws_and_balance": round(n27 / s27, 4) if s27 else None,
        }
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(f"{len(out['vintages'])} vintages -> {OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
