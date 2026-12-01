"""Shared checks for the STEO extraction scripts (BAEA-003-R1 R07, R08, R09).

Standard library only, so the checks can be tested without openpyxl or the workbooks.
Every check raises ExtractionError instead of guessing; nothing here fills a gap.
"""
import calendar, hashlib, math, pathlib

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


def select_rows(rows, codes, sheet, width):
    """Rows for the expected series codes (R08).

    Missing expected codes fail. A code that appears more than once is accepted only if every
    occurrence carries identical values over the date columns; the repeats are returned so the
    output can record them. Differing duplicates fail, so no row is chosen silently.
    """
    found = {}
    for i, r in enumerate(rows):
        code = r[0] if r else None
        if isinstance(code, str) and (codes is None or code in codes):
            found.setdefault(code, []).append((i, r))
    if codes is not None:
        missing = sorted(set(codes) - set(found))
        if missing:
            raise ExtractionError(f"{sheet}: expected series missing {missing}")
    chosen, dups = {}, {}
    for code, occ in found.items():
        vals = [tuple(r[2:2 + width]) for _, r in occ]
        if any(v != vals[0] for v in vals[1:]):
            raise ExtractionError(f"{sheet}: series {code} appears in rows {[i + 1 for i, _ in occ]} with different values")
        chosen[code] = occ[0][1]
        if len(occ) > 1:
            dups[code] = {"sheet_rows_1_based": [i + 1 for i, _ in occ], "values_identical": True}
    return chosen, dups


def require_text(rows, needle, sheet, max_rows=None):
    """Fail unless the header or notes of a sheet state the expected unit (R08: units)."""
    for r in rows[:max_rows] if max_rows else rows:
        for c in r[:2]:
            if isinstance(c, str) and needle.lower() in c.lower():
                return c.strip()
    raise ExtractionError(f"{sheet}: expected text {needle!r} not found")
