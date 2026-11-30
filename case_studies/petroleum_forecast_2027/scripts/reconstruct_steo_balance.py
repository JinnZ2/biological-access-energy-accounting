"""Reconstruct EIA STEO Table 3a world liquids balance from the preserved base workbooks.

Reads only files under evidence/original/eia_steo/. Writes evidence/derived/steo_table3a_reconstruction.json.
No assumption of the forecast is modified. Annual values are day-weighted means of monthly values,
which is the aggregation that reproduces the published annual figures (checked in the known-answer test).
"""
import calendar, json, pathlib
import openpyxl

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

def read(path):
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True)["3atab"]
    rows = list(ws.iter_rows(values_only=True))
    dates, y = [], None
    for yy, mm in zip(rows[2][2:], rows[3][2:]):
        y = yy or y
        dates.append((y, list(calendar.month_abbr).index(mm)))
    data = {}
    for r in rows:
        if r[0] in SERIES and r[0] not in data:
            data[r[0]] = list(r[2:2 + len(dates)])
    return rows[3][0], dates, data

def annual(vals, dates, year):
    idx = [i for i, d in enumerate(dates) if d[0] == year]
    if not idx or any(vals[i] is None for i in idx):
        return None
    w = [calendar.monthrange(year, dates[i][1])[1] for i in idx]
    return sum(vals[i] * x for i, x in zip(idx, w)) / sum(w)

def main():
    out = {"source_dir": "evidence/original/eia_steo", "aggregation": "day-weighted mean of monthly values",
           "series": SERIES, "vintages": {}}
    for v in VINTAGES:
        f = ORIG / f"{v}26_base.xlsx"
        fd, dates, data = read(f)
        ident = max(abs((data["patc_world"][i] - data["papr_world"][i]) - data["t3_stchange_world"][i]) for i in range(len(dates)))
        comp = max(abs(data["t3_stchange_world"][i] - data["t3_stchange_us"][i] - data["t3_stchange_ooecd"][i] - data["t3_stchange_noecd"][i]) for i in range(len(dates)))
        ann = {k: {str(yr): (None if (a := annual(data[k], dates, yr)) is None else round(a, 4)) for yr in (2025, 2026, 2027)} for k in SERIES}
        s27, n27 = ann["t3_stchange_world"]["2027"], ann["t3_stchange_noecd"]["2027"]
        out["vintages"][v + "26"] = {
            "file": f.name, "forecast_date_in_file": fd,
            "max_abs_identity_residual_consumption_minus_production_vs_net_withdrawals": ident,
            "max_abs_component_residual_world_vs_sum_of_regions": comp,
            "annual": ann,
            "derived_2027_share_of_world_build_in_other_inventory_draws_and_balance": round(n27 / s27, 4) if s27 else None,
        }
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(f"{len(out['vintages'])} vintages -> {OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
