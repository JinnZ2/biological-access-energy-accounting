"""Shared checks for the STEO extraction scripts (BAEA-003-R1 R07, R08, R09; R2 R18; R3 R20).

Standard library only, so the checks can be tested without openpyxl or the workbooks.
Every check raises ExtractionError instead of guessing; nothing here fills a gap.
"""
import calendar, hashlib, math, pathlib, re

MONTH_ABBR = list(calendar.month_abbr)  # ['', 'Jan', ..., 'Dec']
NOT_PUBLISHED = (None, "", "-", "--", "NA", "n/a")


class ExtractionError(Exception):
    pass


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def parse_dates(year_row, month_row):
    """Column dates from the year and month header rows.

    Years are carried forward across blank cells, as the workbook prints a year once.
    Returns a list of (year, month) or None for columns with no month label.
    Fails on an unknown month label, a non-integer year, a duplicated (year, month) or
    dates that are not strictly increasing (R08: missing or duplicated dates).
    """
    out, y, seen, last = [], None, set(), None
    for yy, mm in zip(year_row, month_row):
        if yy not in (None, ""):
            if not isinstance(yy, int) or isinstance(yy, bool) or not 1900 <= yy <= 2100:
                raise ExtractionError(f"year header {yy!r} is not a calendar year")
            y = yy
        if mm in (None, ""):
            out.append(None)
            continue
        if mm not in MONTH_ABBR[1:]:
            raise ExtractionError(f"month header {mm!r} is not a month abbreviation")
        if y is None:
            raise ExtractionError("month header before any year header")
        d = (y, MONTH_ABBR.index(mm))
        if d in seen:
            raise ExtractionError(f"duplicate date column {d[0]}-{d[1]:02d}")
        if last and d <= last:
            raise ExtractionError(f"date columns not increasing at {d[0]}-{d[1]:02d}")
        seen.add(d); last = d
        out.append(d)
    if not seen:
        raise ExtractionError("no date columns found")
    return out


def value(x, where):
    """A finite number, or None for an explicit not-published marker. Anything else fails."""
    if isinstance(x, bool):
        raise ExtractionError(f"{where}: boolean {x!r} is not a value")
    if isinstance(x, (int, float)):
        if not math.isfinite(x):
            raise ExtractionError(f"{where}: nonfinite value {x!r}")
        return float(x)
    if isinstance(x, str) and x.strip() in NOT_PUBLISHED:
        return None
    if x in NOT_PUBLISHED:
        return None
    raise ExtractionError(f"{where}: unexpected cell {x!r}")


def annual_mean(vals, dates, year, where="series"):
    """Day-weighted annual mean, only for a complete calendar year (R07).

    Returns (annual_value_or_None, partial_or_None). annual_value is set only if the year has
    exactly twelve distinct months, each with a finite value. Otherwise annual_value is None and
    partial records which months have values, which are missing and the day-weighted mean of the
    months present, labelled as a partial-period observation and never as an annual average.
    Leap years are weighted by calendar.monthrange (February 29 days).
    """
    if not isinstance(year, int) or isinstance(year, bool):
        raise ExtractionError(f"{where}: year {year!r} is not an integer")
    if len(vals) != len(dates):
        raise ExtractionError(f"{where}: {len(vals)} values for {len(dates)} date columns")
    months, present = [], []
    for i, d in enumerate(dates):
        if d is None or d[0] != year:
            continue
        if d[1] in months:
            raise ExtractionError(f"{where}: duplicate month {year}-{d[1]:02d}")
        months.append(d[1])
        v = value(vals[i], f"{where} {year}-{d[1]:02d}")
        if v is not None:
            present.append((d[1], v))
    if not months:
        return None, None
    if sorted(m for m, _ in present) == list(range(1, 13)):
        w = [calendar.monthrange(year, m)[1] for m, _ in present]
        return sum(v * x for (_, v), x in zip(present, w)) / sum(w), None
    missing = sorted(set(range(1, 13)) - {m for m, _ in present})
    partial = {"year": year, "status": "PARTIAL_PERIOD_NOT_ANNUAL",
               "months_with_values": sorted(m for m, _ in present), "months_missing": missing,
               "day_weighted_mean_of_months_with_values": None}
    if present:
        w = [calendar.monthrange(year, m)[1] for m, _ in present]
        partial["day_weighted_mean_of_months_with_values"] = round(sum(v * x for (_, v), x in zip(present, w)) / sum(w), 4)
    return None, partial


CODE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
FOOTNOTE_RE = re.compile(r"\(([a-z])\)")
DUPLICATE_COMPARISON_SCOPE = ("Compared for every occurrence: series code (column A), description (column B), nearest preceding "
                              "section heading (a row with no code and text in column B), footnote markers such as '(a)' in the "
                              "description and heading, and every value over the date columns. Not compared: cell formatting, "
                              "comments, hidden rows, sheet notes beyond the heading, and why EIA repeats the row.")
# BAEA-003-R3 R20 (2026-11-30). DUPLICATE_COMPARISON_SCOPE above is the R2 scope and is kept unchanged. The R3
# scope is built per sheet by comparison_scope_r3(), because what is compared now depends on the sheet's note.

# Break-marker conventions stated in the sheet notes of the preserved STEO workbooks. Only these exact phrases
# are mapped to a formatting property. Any other note text maps to UNRECOGNIZED, and nothing is guessed.
DECLARED_MARKER_PHRASES = {
    "historical data with no shading; estimates and forecasts are shaded gray": "SHADING",
    "historical data printed in bold; estimates and forecasts in italics": "BOLD_ITALIC",
}
# Which formatting property carries each declared marker. A format signature is (fill, bold, italic, number_format).
MARKER_PROPERTIES = {"SHADING": ("fill",), "BOLD_ITALIC": ("bold", "italic")}
FORMAT_PROPERTIES = ("fill", "bold", "italic", "number_format")
MARKER_DECLARATIONS = ("SHADING", "BOLD_ITALIC", "NONE_DECLARED", "UNRECOGNIZED", "UNSPECIFIED")


def declared_marker(note):
    """Map a sheet's break note to a declared marker (R3 R20). None or empty -> NONE_DECLARED."""
    if note is None or not str(note).strip():
        return "NONE_DECLARED"
    t = " ".join(str(note).lower().split())
    hits = {m for ph, m in DECLARED_MARKER_PHRASES.items() if ph in t}
    return hits.pop() if len(hits) == 1 else "UNRECOGNIZED"


def comparison_scope_r3(marker, compared_formatting):
    base = ("Compared for every occurrence: series code, description, nearest preceding section heading, footnote "
            "markers and every value over the date columns.")
    if marker in MARKER_PROPERTIES and compared_formatting:
        return (base + f" Also compared, column by column: the formatting property the sheet note names as the "
                f"historical/forecast marker ({marker}: {', '.join(MARKER_PROPERTIES[marker])}), which decides the "
                "classification, and the other formatting properties ("
                + ", ".join(p for p in FORMAT_PROPERTIES if p not in MARKER_PROPERTIES[marker])
                + "), which are recorded but do not decide it because the note gives them no meaning. Not compared: "
                "comments, hidden rows (not available in read-only mode; see the R3 inspection), and why EIA repeats the row.")
    if marker == "NONE_DECLARED":
        return base + " The caller declared that the sheet states no formatting marker, so formatting was not compared."
    return base + f" Formatting was not compared (marker {marker}); the classification cannot be identical within scope."


def row_context(rows, i):
    """Nearest preceding section heading for row i, or None (R2 R18)."""
    for j in range(i - 1, -1, -1):
        r = rows[j]
        if r and len(r) > 1 and r[0] in (None, "") and isinstance(r[1], str) and r[1].strip():
            return r[1].strip(), j
    return None, None


def occurrence(rows, i, width, source_file, formats=None):
    r = rows[i]
    desc = r[1].strip() if len(r) > 1 and isinstance(r[1], str) else None
    sec, sj = row_context(rows, i)
    vals = tuple(r[2:2 + width])
    o = {"locator": {"file": source_file, "row_1_based": i + 1},
         "code": r[0], "description": desc,
         "section_heading": sec, "section_heading_row_1_based": None if sj is None else sj + 1,
         "footnote_markers": sorted(set(FOOTNOTE_RE.findall(desc or "")) | set(FOOTNOTE_RE.findall(sec or ""))),
         "values_sha256": hashlib.sha256(repr(vals).encode()).hexdigest(), "_values": vals}
    f = None if formats is None else formats.get(i)
    if f is not None:
        f = tuple(tuple(x) for x in f[:width])
        o["format_signature_sha256"] = hashlib.sha256(repr(f).encode()).hexdigest()
    o["_formats"] = f
    return o


def classify_duplicate(occ):
    """VERIFIED_DUPLICATE, NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED or CONFLICTING (R2 R18).

    Kept as the R2 classifier. BAEA-003-R3 R20 (2026-11-30): select_rows now uses classify_duplicate_r3, because
    VERIFIED_DUPLICATE reads wider than the comparison this function makes (formatting is never compared).
    """
    if any(o["_values"] != occ[0]["_values"] for o in occ[1:]):
        return "CONFLICTING", "values differ between occurrences"
    meta = [(o["description"], o["section_heading"], tuple(o["footnote_markers"])) for o in occ]
    if any(m[0] is None or m[1] is None for m in meta):
        return "NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED", "description or section heading is missing for an occurrence"
    if any(m != meta[0] for m in meta[1:]):
        diff = [k for k, idx in (("description", 0), ("section_heading", 1), ("footnote_markers", 2)) if any(m[idx] != meta[0][idx] for m in meta[1:])]
        return "NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED", f"values identical but {diff} differ"
    return "VERIFIED_DUPLICATE", "values and all compared metadata identical"


def _differing_columns(occ, props, width):
    idx = [FORMAT_PROPERTIES.index(p) for p in props]
    base = occ[0]["_formats"]
    return [c for c in range(min(width, len(base))) if any(tuple(o["_formats"][c][k] for k in idx) != tuple(base[c][k] for k in idx) for o in occ[1:])]


def classify_duplicate_r3(occ, marker, width):
    """Classification qualified by the comparison actually made (BAEA-003-R3 R20).

    Returns (classification, reason, formatting_report). Classifications:
      CONFLICTING: values differ.
      NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED: values identical; description, heading or footnotes differ or are missing.
      NUMERICALLY_IDENTICAL_FORMATTING_NOT_COMPARED: values and metadata identical, but the sheet's marker is
        unrecognized or unspecified, or an occurrence has no formatting, so temporal classification is unknown.
      NUMERICALLY_IDENTICAL_DECLARED_MARKER_CONFLICT: values and metadata identical, but the property the sheet
        note names as the historical/forecast marker differs between occurrences.
      IDENTICAL_WITHIN_COMPARISON_SCOPE: values, metadata and the declared marker property identical, or the
        caller declared that the sheet states no marker. Not a claim that the rows are the same series beyond that scope.
    Formatting properties the note does not name are recorded under undeclared_formatting_differences and do not
    decide the classification: the note gives them no meaning, and none is assumed.
    """
    cls, why = classify_duplicate(occ)
    rep = {"declared_marker": marker, "formatting_compared": False, "declared_marker_properties": list(MARKER_PROPERTIES.get(marker, ())),
           "declared_marker_differing_columns": None, "undeclared_formatting_differences": None}
    if cls != "VERIFIED_DUPLICATE":
        return cls, why, rep
    if marker == "NONE_DECLARED":
        return "IDENTICAL_WITHIN_COMPARISON_SCOPE", "values and metadata identical; no formatting marker declared for the sheet", rep
    if marker not in MARKER_PROPERTIES:
        return "NUMERICALLY_IDENTICAL_FORMATTING_NOT_COMPARED", f"values and metadata identical; marker {marker}, so temporal classification was not compared", rep
    if any(o["_formats"] is None for o in occ):
        return "NUMERICALLY_IDENTICAL_FORMATTING_NOT_COMPARED", f"values and metadata identical; marker {marker} declared but formatting missing for an occurrence", rep
    rep["formatting_compared"] = True
    dm = _differing_columns(occ, MARKER_PROPERTIES[marker], width)
    rep["declared_marker_differing_columns"] = [c + 3 for c in dm]  # 1-based sheet columns (C = 3)
    rep["undeclared_formatting_differences"] = {p: len(_differing_columns(occ, (p,), width)) for p in FORMAT_PROPERTIES if p not in MARKER_PROPERTIES[marker]}
    if dm:
        return "NUMERICALLY_IDENTICAL_DECLARED_MARKER_CONFLICT", f"values and metadata identical; declared marker {marker} differs in {len(dm)} date columns", rep
    return "IDENTICAL_WITHIN_COMPARISON_SCOPE", f"values, metadata and declared marker ({marker}) identical", rep


def select_rows(rows, codes, sheet, width, source_file=None, formats=None, marker="UNSPECIFIED"):
    """Rows for the expected series codes (R1 R08; corrected under R2 R18 and R3 R20).

    Missing expected codes fail. Every code that appears more than once in the sheet is recorded,
    selected or not, with each occurrence's locator, description, section heading, footnote markers,
    a hash of its values and, where given, a hash of its formatting, and a classification from
    classify_duplicate_r3. A selected code that is not IDENTICAL_WITHIN_COMPARISON_SCOPE fails.
    An unselected repeat is recorded and does not fail.

    formats: optional {row_index_0_based: [(fill, bold, italic, number_format), ...]} over the date columns.
    marker: the sheet's declared break marker (see declared_marker). The default UNSPECIFIED means the caller
    did not say, so a selected repeat cannot be classified identical within scope (R3 R20).
    """
    if marker not in MARKER_DECLARATIONS:
        raise ExtractionError(f"{sheet}: marker {marker!r} not in {MARKER_DECLARATIONS}")
    where = f"{source_file or '?'} {sheet}"
    found = {}
    for i, r in enumerate(rows):
        code = r[0] if r else None
        if isinstance(code, str) and CODE_RE.match(code):
            found.setdefault(code, []).append(i)
    if codes is not None:
        missing = sorted(set(codes) - set(found))
        if missing:
            raise ExtractionError(f"{sheet}: expected series missing {missing}")
    chosen, dups = {}, {}
    for code, idx in found.items():
        selected = codes is None or code in codes
        if len(idx) > 1:
            occ = [occurrence(rows, i, width, source_file, formats) for i in idx]
            cls, why, rep = classify_duplicate_r3(occ, marker, width)
            ok = cls == "IDENTICAL_WITHIN_COMPARISON_SCOPE"
            dups[code] = {"sheet_rows_1_based": [i + 1 for i in idx], "values_identical": cls != "CONFLICTING",
                          "classification": cls, "classification_reason": why, "selected_for_extraction": selected,
                          "selected_occurrence_row_1_based": idx[0] + 1 if selected and ok else None,
                          "comparison_scope": comparison_scope_r3(marker, rep["formatting_compared"]),
                          "formatting_comparison": rep,
                          "occurrences": [{k: v for k, v in o.items() if not k.startswith("_")} for o in occ]}
            if selected and cls == "CONFLICTING":
                raise ExtractionError(f"{where}: series {code} appears in rows {[i + 1 for i in idx]} with different values (CONFLICTING)")
            if selected and cls == "NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED":
                raise ExtractionError(f"{where}: series {code} appears in rows {[i + 1 for i in idx]} with identical values but unresolved metadata: {why} (R2 R18)")
            if selected and not ok:
                raise ExtractionError(f"{where}: series {code} appears in rows {[i + 1 for i in idx]}: {cls}: {why} (R3 R20)")
        if selected:
            chosen[code] = rows[idx[0]]
    return chosen, dups


def format_signature(cell):
    """(fill, bold, italic, number_format) of an openpyxl cell, as plain values (R3 R20). Needs no import here."""
    fill = getattr(cell, "fill", None)
    fc = getattr(fill, "fgColor", None) if fill is not None else None
    if fc is None:
        f = (getattr(fill, "fill_type", None), None, None, 0.0)
    else:
        v = fc.rgb if fc.type == "rgb" else fc.theme if fc.type == "theme" else fc.indexed
        f = (fill.fill_type, fc.type, v if isinstance(v, (int, str)) else None, round(float(fc.tint or 0), 2))
    font = getattr(cell, "font", None)
    return (f, bool(font is not None and font.b), bool(font is not None and font.i), getattr(cell, "number_format", None))


def read_sheet(ws, width_hint=None):
    """Values and format signatures from an openpyxl read-only worksheet (R3 R20).

    Returns (rows, formats) where rows matches iter_rows(values_only=True) and formats maps a 0-based row index
    to the format signatures of columns C onward, for rows with a series code. Formatting of other rows is not kept.
    """
    rows, formats = [], {}
    for i, r in enumerate(ws.iter_rows()):
        vals = tuple(getattr(c, "value", None) for c in r)
        rows.append(vals)
        if vals and isinstance(vals[0], str) and CODE_RE.match(vals[0]):
            formats[i] = [format_signature(c) for c in r[2:]]
    return rows, formats


def require_text(rows, needle, sheet, max_rows=None):
    """Fail unless the header or notes of a sheet state the expected unit (R08: units)."""
    for r in rows[:max_rows] if max_rows else rows:
        for c in r[:2]:
            if isinstance(c, str) and needle.lower() in c.lower():
                return c.strip()
    raise ExtractionError(f"{sheet}: expected text {needle!r} not found")
