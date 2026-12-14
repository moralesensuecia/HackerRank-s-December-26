"""
Snapshot: evidence available at as_of date.

THE MOST IMPORTANT ETHICS RULE:
    NEVER use evidence after as_of. That is leakage / cheating.
    If a report is dated 2026-12-13 and as_of is 2026-12-12,
    it does NOT exist for this decision. Ignore it completely.

Encapsulation:
    - _parse_date is private: only this file knows how to parse dates.
    - _is_available is private: only this file decides what is visible.
    - Public API is only: filter_by_as_of(rows, as_of)
      Outside code asks, gets clean rows, cannot touch the DB.
"""
from __future__ import annotations

from datetime import date

def _parse_date(value: object) -> date | None:
    """
    Private: parse '2026-12-12', '2026/12/12', ' 2026-12-12 ' -> date.

    Returns None for '', None, 'null'. Raises ValueError for garbage.
    Normalizes: strip spaces, replace '/' with '-'.
    """
    if value is None:
        return None
    if isinstance(value, date):
        return value
    text = str(value).strip().lower().replace("/", "-")
    if text in ("", "none", "null", "nan"):
        return None
    try:
        # YYYY-MM-DD, sorted format: string compare == date compare
        year, month, day = text.split("-")
        return date(int(year), int(month), int(day))
    except Exception:
        raise ValueError(f"Invalid date: {value!r}. Expected YYYY-MM-DD.")

def _is_available(row_date: object, as_of: date) -> bool:
    """
    Private: True if row_date <= as_of.

    Rule: equal date IS available. as_of is inclusive.
    Row with no date (None) -> NOT available, we cannot prove it.
    """
    parsed = _parse_date(row_date)
    if parsed is None:
        return False
    return parsed <= as_of

def filter_by_as_of(
    rows: list[dict],
    as_of: str | date,
    date_key: str = "report_date",
) -> list[dict]:
    """
    Public: return only rows available at as_of, sorted.

    Sorting (deterministic, easy to audit):
        1. By date, oldest -> newest (menor a mayor)
        2. By scope_id, A -> Z (abecedario)
        3. By ad_id, A -> Z (abecedario)

    Same input -> same output, always. No randomness.
    """
    # Normalize as_of once, private helper does the cleaning
    as_of_date = _parse_date(as_of)
    if as_of_date is None:
        raise ValueError(f"as_of is required, got {as_of!r}")

    # Normalize date_key: case-insensitive, strip spaces
    key = str(date_key).strip().lower()

    filtered: list[dict] = []
    for row in rows:
        # Normalize row keys to lower, to survive 'Report_Date' vs 'report_date'
        norm = {str(k).strip().lower(): v for k, v in row.items()}
        row_date = norm.get(key)
        if _is_available(row_date, as_of_date):
            filtered.append(row)

    # Deterministic sort: date, then scope, then ad - all menor a mayor / A-Z
    def _sort_key(r: dict) -> tuple:
        norm = {str(k).strip().lower(): v for k, v in r.items()}
        d = _parse_date(norm.get(key)) or date(1900, 1, 1)
        scope = str(norm.get("scope_id") or "").strip().lower()
        ad = str(norm.get("ad_id") or "").strip().lower()
        return (d, scope, ad)

    filtered.sort(key=_sort_key)
    return filtered