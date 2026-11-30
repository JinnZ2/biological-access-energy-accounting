"""Extract regional series from the preserved EIA STEO 2026 base workbooks (BAEA-003-A §5-6, BAEA-003-B §2).

Reads evidence/original/eia_steo/*_base.xlsx only. Writes evidence/derived/steo_regional_series.json.
Annual values: day-weighted mean of monthly values (same aggregation as reconstruct_steo_balance.py).
Also records the last month with a published value. For series EIA does not forecast (blank or '-'
after some month), that month is the latest value the vintage publishes. It is not a physical
measurement date: the historical/forecast break is not published in the workbook and is not inferred.
"""
import calendar, json, pathlib
import openpyxl

ROOT = pathlib.Path(__file__).resolve().parents[1]
ORIG = ROOT / "evidence/original/eia_steo"
OUT = ROOT / "evidence/derived/steo_regional_series.json"
VINTAGES = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov"]
WANT = {
    "3ctab": {"papr_sa": "Saudi Arabia total liquids production", "papr_rs": "Russia total liquids production"},
    "3dtab": {"copr_sa": "Saudi Arabia crude oil production", "copr_rs": "Russia crude oil production"},
    "3etab": None,  # every consumption row with a code
}

def dates_of(rows):
    out, y = [], None
    for yy, mm in zip(rows[2][2:], rows[3][2:]):
        y = yy or y
        out.append((y, list(calendar.month_abbr).index(mm)) if mm else None)
    return out

def annual(vals, dates, year):
    idx = [i for i, d in enumerate(dates) if d and d[0] == year]
    if not idx or any(not isinstance(vals[i], (int, float)) for i in idx):
        return None
    w = [calendar.monthrange(year, dates[i][1])[1] for i in idx]
    return round(sum(vals[i] * x for i, x in zip(idx, w)) / sum(w), 4)

def main():
    out = {"source_dir": "evidence/original/eia_steo", "aggregation": "day-weighted mean of monthly values",
           "note": "A null annual value means at least one month in that year is blank or '-' in the workbook (EIA does not publish that series for that year).",
           "vintages": {}}
    for v in VINTAGES:
        wb = openpyxl.load_workbook(ORIG / f"{v}26_base.xlsx", read_only=True, data_only=True)
        vo = {}
        for sh, want in WANT.items():
            rows = list(wb[sh].iter_rows(values_only=True))
            d = dates_of(rows)
            for r in rows:
                code, label = r[0], r[1]
                if not isinstance(code, str) or code in vo or code == "Table of Contents":
                    continue
                if want is not None and code not in want:
                    continue
                if want is None and not code.startswith("patc_"):
                    continue
                vals = list(r[2:2 + len(d)])
                monthly = None
                if want is not None:  # Saudi and Russia: keep 2026 monthly values for the revision trace
                    monthly = {f"{d[i][0]}-{d[i][1]:02d}": (round(x, 4) if isinstance(x, (int, float)) else None)
                               for i, x in enumerate(vals) if d[i] and d[i][0] == 2026}
                pub = [d[i] for i, x in enumerate(vals) if d[i] and isinstance(x, (int, float))]
                vo[code] = {"sheet": sh, "label": (want or {}).get(code, str(label).strip()),
                            "annual": {str(y): annual(vals, d, y) for y in (2025, 2026, 2027)},
                            "last_month_with_value": f"{pub[-1][0]}-{pub[-1][1]:02d}" if pub else None}
                if monthly is not None:
                    vo[code]["monthly_2026"] = monthly
        out["vintages"][v + "26"] = vo
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(f"{len(out['vintages'])} vintages -> {OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
