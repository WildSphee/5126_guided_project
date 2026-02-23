"""
utils.py — Data-cleaning helpers for the NBA analytics pipeline.
"""
from __future__ import annotations

import re
import pandas as pd


def parse_height(s: str | None) -> int | None:
    """Convert a height string like '6-6' or "6'6\"" to total inches.

    Returns None if the input is missing or unparseable.
    """
    if not s or not isinstance(s, str):
        return None
    # Handle "6-6" or "6'6\"" formats
    m = re.match(r"(\d+)['\-](\d+)", s.strip())
    if m:
        feet, inches = int(m.group(1)), int(m.group(2))
        return feet * 12 + inches
    return None


def parse_salary(s: str | int | float | None) -> int | None:
    """Convert a salary string like '$12,345,678' to an integer.

    Returns None if the input is missing or zero.
    """
    if s is None:
        return None
    if isinstance(s, (int, float)):
        val = int(s)
        return val if val > 0 else None
    cleaned = re.sub(r"[$,\s]", "", str(s))
    if not cleaned or cleaned in ("", "-", "—"):
        return None
    try:
        val = int(cleaned)
        return val if val > 0 else None
    except ValueError:
        return None


def clean_season(s: str | None) -> str | None:
    """Normalise various season string formats to 'YYYY-YY'.

    Examples:
        '2014-15' → '2014-15'  (unchanged)
        '2014-2015' → '2014-15'
        '2014' → '2014-15'
    """
    if not s or not isinstance(s, str):
        return None
    s = s.strip()
    # Already in correct format: '2014-15'
    m = re.match(r"^(\d{4})-(\d{2})$", s)
    if m:
        return s
    # Four-digit-four-digit: '2014-2015'
    m = re.match(r"^(\d{4})-(\d{4})$", s)
    if m:
        start = m.group(1)
        end_yy = m.group(2)[-2:]
        return f"{start}-{end_yy}"
    # Just a start year: '2014'
    m = re.match(r"^(\d{4})$", s)
    if m:
        year = int(m.group(1))
        return f"{year}-{str(year + 1)[-2:]}"
    return s


def filter_seasons(
    df: pd.DataFrame,
    season_col: str = "season",
    start: str = "2014-15",
    end: str = "2023-24",
) -> pd.DataFrame:
    """Return rows where `season_col` is within [start, end] inclusive.

    Comparison is done lexicographically on 'YYYY-YY' strings, which
    sorts correctly for NBA seasons.
    """
    mask = (df[season_col] >= start) & (df[season_col] <= end)
    return df[mask].reset_index(drop=True)
