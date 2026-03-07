"""
Data cleaning module.
Removes junk rows and normalizes numeric strings from extracted DataFrames.

Handles:
- Rows that are mostly empty (headers, footers repeated across pages)
- Page numbers, footnote markers, separator lines
- Currency symbols, commas, parenthetical negatives: (1,234) → -1234
- European number formats: 1.234,56 → 1234.56
- Trailing/leading whitespace in all cells
"""

import re
import pandas as pd
from typing import Optional

# Patterns for rows we always drop
JUNK_ROW_PATTERNS = [
    r"^page\s+\d+",                # "Page 1", "Page 1 of 10"
    r"^\d+\s+of\s+\d+$",           # "1 of 10"
    r"^[-–—=_\.]{3,}$",            # "---", "===", "..."
    r"^\*+$",                       # "***"
    r"^f-\d+$",                     # footnote markers like "f-1"
    r"^\(\d+\)$",                   # standalone "(1)" footnote refs
    r"^see\s+note",                 # "See Note 14"
    r"^ver\s+nota",                 # "Ver Nota 14" (Spanish)
    r"^continued",                  # "Continued on next page"
    r"^continua",
]

_JUNK_PATTERN = re.compile(
    "|".join(JUNK_ROW_PATTERNS), re.IGNORECASE
)


def clean_dataframes(tables: list[pd.DataFrame]) -> list[pd.DataFrame]:
    """Run all cleaning steps on a list of DataFrames."""
    cleaned = []
    for df in tables:
        df = _fill_none(df)
        df = _strip_whitespace(df)
        df = _drop_mostly_empty_rows(df)
        df = _drop_junk_rows(df)
        df = _normalize_numbers(df)
        df = _drop_duplicate_rows(df)
        if not df.empty:
            cleaned.append(df)
    return cleaned


def _fill_none(df: pd.DataFrame) -> pd.DataFrame:
    """Replace None/NaN with empty string."""
    return df.fillna("").astype(str)


def _strip_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    """Strip leading/trailing whitespace from all cells."""
    return df.apply(lambda col: col.str.strip())


def _drop_mostly_empty_rows(df: pd.DataFrame, threshold: float = 0.6) -> pd.DataFrame:
    """Drop rows where more than `threshold` fraction of cells are empty."""
    def row_is_mostly_empty(row):
        empty = sum(1 for cell in row if cell == "")
        return empty / len(row) >= threshold

    mask = df.apply(row_is_mostly_empty, axis=1)
    return df[~mask].reset_index(drop=True)


def _drop_junk_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Drop rows where the first non-empty cell matches a junk pattern."""
    def is_junk(row):
        first_val = next((cell for cell in row if cell), "")
        return bool(_JUNK_PATTERN.match(first_val))

    mask = df.apply(is_junk, axis=1)
    return df[~mask].reset_index(drop=True)


def _drop_duplicate_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Drop fully duplicate rows after normalization."""
    return df.drop_duplicates().reset_index(drop=True)


def _normalize_numbers(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize numeric strings throughout the DataFrame."""
    return df.apply(lambda col: col.map(_normalize_cell))


def _normalize_cell(cell: str) -> str:
    """
    Convert a cell string to a clean numeric string where possible.
    Examples:
      "(1,234)"   → "-1234"
      "$1,234.56" → "1234.56"
      "1.234,56"  → "1234.56"   (European format)
      "1,234"     → "1234"
    Non-numeric strings are returned as-is.
    """
    s = cell.strip()

    # Parenthetical negatives: (1,234.56) → -1234.56
    is_negative = s.startswith("(") and s.endswith(")")
    if is_negative:
        s = s[1:-1]

    # Remove currency symbols and common noise
    s = re.sub(r"[$€£¥₹]", "", s)
    s = re.sub(r"\s", "", s)    # remove internal spaces

    # Detect European format: 1.234,56 (period as thousands, comma as decimal)
    if re.match(r"^\d{1,3}(\.\d{3})+(,\d+)?$", s):
        s = s.replace(".", "").replace(",", ".")

    # Standard format: remove thousands separator commas
    elif re.match(r"^\d{1,3}(,\d{3})+(\.\d+)?$", s):
        s = s.replace(",", "")

    # Remove trailing percent signs (keep the number)
    s = s.rstrip("%")

    # Try to confirm it's now a valid number
    try:
        float(s)
        return f"-{s}" if is_negative else s
    except ValueError:
        # Not a number — return original cell unchanged
        return cell


def parse_number(cell: str) -> Optional[float]:
    """
    Parse a cleaned cell string into a float.
    Returns None if the cell is not numeric.
    """
    normalized = _normalize_cell(cell)
    try:
        return float(normalized)
    except ValueError:
        return None
