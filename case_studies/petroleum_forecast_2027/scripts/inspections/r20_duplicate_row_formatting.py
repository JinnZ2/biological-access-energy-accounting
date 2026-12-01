"""BAEA-003-R3 R20 check: does cell formatting differ between occurrences of repeated series codes?

Read-only inspection of the preserved EIA STEO base workbooks (evidence/original/eia_steo/*_base.xlsx).
For every sheet and code that steo_common records as repeated, it compares, column by column over the
date columns (C:BV, January 2022 to December 2027), the following properties of the two occurrences:
fill (type, theme or indexed colour and tint), bold, italic, number format, row hidden status and cell
comments. It also records which date columns carry the gray estimate/forecast fill (theme 0, tint about
-0.05) and the sheet's own break note.

Writes evidence/derived/inspections/r20_duplicate_row_formatting.json. Requires openpyxl
(requirements-extract.txt). This script does not change extraction, and it does not assign meaning
to formatting beyond what the sheet notes state.
"""
import json, pathlib, hashlib, datetime
import openpyxl

CS = pathlib.Path(__file__).resolve().parents[2]
ORIG = CS / "evidence/original/eia_steo"
OUT = CS / "evidence/derived/inspections/r20_duplicate_row_formatting.json"
TARGETS = {"3atab": "papr_world", "3etab": "patc_world", "3ctab": "papr_opecplus", "3dtab": "copr_opecplus", "4atab": "COPRPUS"}
FIRST_COL, LAST_COL = 3, 74  # C = Jan 2022 ... BV = Dec 2027
GRAY = ("theme", 0, -0.05)


def month(c):
    i = c - FIRST_COL
    return f"{2022 + i // 12}-{i % 12 + 1:02d}"


def colour(c):
    v = c.rgb if c.type == "rgb" else c.theme if c.type == "theme" else c.indexed
    return (c.type, v, round(c.tint or 0, 2))


def break_note(ws):
    for r in range(1, ws.max_row + 1):
        for c in (1, 2):
            v = ws.cell(r, c).value
            if isinstance(v, str) and "approximate break" in v.lower():
                return v.strip()
    return None


def main():
    out = {"script": "scripts/inspections/r20_duplicate_row_formatting.py", "work_order": "BAEA-003-R3 R20",
           "columns": f"{month(FIRST_COL)} to {month(LAST_COL)}", "gray_fill_definition": list(GRAY), "rows": []}
    for f in sorted(ORIG.glob("*_base.xlsx")):
        wb = openpyxl.load_workbook(f)
        for sh, code in TARGETS.items():
            ws = wb[sh]
            rows = [r for r in range(1, ws.max_row + 1) if ws.cell(r, 1).value == code]
            props = {
                "fill": lambda x: colour(x.fill.fgColor), "bold": lambda x: bool(x.font.b),
                "italic": lambda x: bool(x.font.i), "number_format": lambda x: x.number_format}
            diffs = {}
            for name, fn in props.items():
                seqs = [[fn(ws.cell(r, c)) for c in range(FIRST_COL, LAST_COL + 1)] for r in rows]
                diffs[name] = [month(FIRST_COL + i) for i in range(len(seqs[0])) if any(s[i] != seqs[0][i] for s in seqs[1:])]
            gray = [[month(c) for c in range(FIRST_COL, LAST_COL + 1) if colour(ws.cell(r, c).fill.fgColor) == GRAY] for r in rows]
            out["rows"].append({
                "file": f.name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "sheet": sh, "code": code,
                "rows_1_based": rows, "break_note": break_note(ws),
                "differing_months": {k: (v if len(v) <= 3 else f"{len(v)} months ({v[0]} to {v[-1]})") for k, v in diffs.items()},
                "gray_months_per_occurrence": [(f"{g[0]} to {g[-1]} ({len(g)})" if g else None) for g in gray],
                "hidden": [bool(ws.row_dimensions[r].hidden) for r in rows],
                "comments": [sum(1 for c in range(1, ws.max_column + 1) if ws.cell(r, c).comment) for r in rows]})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(out['rows'])} sheet-code pairs -> {OUT.relative_to(CS)}")


if __name__ == "__main__":
    main()
