"""Shared checks for the STEO extraction scripts (BAEA-003-R1 R07, R08, R09).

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


def row_context(rows, i):
    """Nearest preceding section heading for row i, or None (R2 R18)."""
    for j in range(i - 1, -1, -1):
        r = rows[j]
        if r and len(r) > 1 and r[0] in (None, "") and isinstance(r[1], str) and r[1].strip():
            return r[1].strip(), j
    return None, None


def occurrence(rows, i, width, source_file):
    r = rows[i]
    desc = r[1].strip() if len(r) > 1 and isinstance(r[1], str) else None
    sec, sj = row_context(rows, i)
    vals = tuple(r[2:2 + width])
    return {"locator": {"file": source_file, "row_1_based": i + 1},
            "code": r[0], "description": desc,
            "section_heading": sec, "section_heading_row_1_based": None if sj is None else sj + 1,
            "footnote_markers": sorted(set(FOOTNOTE_RE.findall(desc or "")) | set(FOOTNOTE_RE.findall(sec or ""))),
            "values_sha256": hashlib.sha256(repr(vals).encode()).hexdigest(), "_values": vals}


def classify_duplicate(occ):
    """VERIFIED_DUPLICATE, NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED or CONFLICTING (R2 R18)."""
    if any(o["_values"] != occ[0]["_values"] for o in occ[1:]):
        return "CONFLICTING", "values differ between occurrences"
    meta = [(o["description"], o["section_heading"], tuple(o["footnote_markers"])) for o in occ]
    if any(m[0] is None or m[1] is None for m in meta):
        return "NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED", "description or section heading is missing for an occurrence"
    if any(m != meta[0] for m in meta[1:]):
        diff = [k for k, idx in (("description", 0), ("section_heading", 1), ("footnote_markers", 2)) if any(m[idx] != meta[0][idx] for m in meta[1:])]
        return "NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED", f"values identical but {diff} differ"
    return "VERIFIED_DUPLICATE", "values and all compared metadata identical"


def select_rows(rows, codes, sheet, width, source_file=None):
    """Rows for the expected series codes (R1 R08; corrected under R2 R18).

    Missing expected codes fail. Every code that appears more than once in the sheet is recorded,
    selected or not, with each occurrence's locator, description, section heading, footnote markers
    and a hash of its values, and a classification:
      VERIFIED_DUPLICATE: values and all compared metadata identical (scope: DUPLICATE_COMPARISON_SCOPE);
      NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED: values identical, metadata differ or are missing;
      CONFLICTING: values differ.
    A selected code that is not VERIFIED_DUPLICATE fails: identical numbers alone do not show that two
    rows are the same series. An unselected repeat is recorded and does not fail.
    """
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
            occ = [occurrence(rows, i, width, source_file) for i in idx]
            cls, why = classify_duplicate(occ)
            dups[code] = {"sheet_rows_1_based": [i + 1 for i in idx], "values_identical": cls != "CONFLICTING",
                          "classification": cls, "classification_reason": why, "selected_for_extraction": selected,
                          "selected_occurrence_row_1_based": idx[0] + 1 if selected and cls == "VERIFIED_DUPLICATE" else None,
                          "comparison_scope": DUPLICATE_COMPARISON_SCOPE,
                          "occurrences": [{k: v for k, v in o.items() if k != "_values"} for o in occ]}
            if selected and cls == "CONFLICTING":
                raise ExtractionError(f"{where}: series {code} appears in rows {[i + 1 for i in idx]} with different values (CONFLICTING)")
            if selected and cls != "VERIFIED_DUPLICATE":
                raise ExtractionError(f"{where}: series {code} appears in rows {[i + 1 for i in idx]} with identical values but unresolved metadata: {why} (R2 R18)")
        if selected:
            chosen[code] = rows[idx[0]]
    return chosen, dups


def require_text(rows, needle, sheet, max_rows=None):
    """Fail unless the header or notes of a sheet state the expected unit (R08: units)."""
    for r in rows[:max_rows] if max_rows else rows:
        for c in r[:2]:
            if isinstance(c, str) and needle.lower() in c.lower():
                return c.strip()
    raise ExtractionError(f"{sheet}: expected text {needle!r} not found")
