"""
Excel and CSV extraction using pandas.
For XLSX: auto-selects the most relevant sheet by scanning for financial keywords.
For CSV: reads with encoding detection fallback.
Returns the same output structure as pdf_extractor for uniform downstream processing.
"""

import pandas as pd
from pathlib import Path


# Keywords that suggest a sheet contains financial data
FINANCIAL_SHEET_KEYWORDS = [
    "income", "profit", "loss", "balance", "cash", "financial",
    "statement", "resultado", "estado", "balance", "flujo", "ingresos",
    "p&l", "p & l", "pnl",
]


def extract_from_excel(file_path: Path) -> dict:
    """
    Extract tables from an XLSX file.
    Selects the best sheet(s) based on keyword matching.
    """
    tables: list[pd.DataFrame] = []
    text_blocks: list[str] = []

    excel_file = pd.ExcelFile(file_path)
    sheet_names = excel_file.sheet_names

    # Score each sheet name by how many financial keywords it contains
    def score_sheet(name: str) -> int:
        name_lower = name.lower()
        return sum(1 for kw in FINANCIAL_SHEET_KEYWORDS if kw in name_lower)

    scored = sorted(sheet_names, key=score_sheet, reverse=True)

    # Read top-scoring sheets (all sheets if none match keywords)
    sheets_to_read = [s for s in scored if score_sheet(s) > 0] or sheet_names

    for sheet in sheets_to_read:
        df = pd.read_excel(file_path, sheet_name=sheet, header=None, dtype=str)
        if not df.empty:
            tables.append(df)

    return {"tables": tables, "text_blocks": text_blocks, "warning": None}


def extract_from_csv(file_path: Path) -> dict:
    """
    Extract table from a CSV file with encoding fallback.
    """
    tables: list[pd.DataFrame] = []

    # Try common encodings in order
    for encoding in ("utf-8", "latin-1", "cp1252"):
        try:
            df = pd.read_csv(file_path, header=None, dtype=str, encoding=encoding)
            if not df.empty:
                tables.append(df)
            break
        except UnicodeDecodeError:
            continue

    return {"tables": tables, "text_blocks": [], "warning": None}
