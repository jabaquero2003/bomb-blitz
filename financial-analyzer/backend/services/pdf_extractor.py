"""
PDF extraction using pdfplumber.
Returns raw tables (as list of dicts) and text blocks from each page.
Works best with digitally-native PDFs. Scanned/image PDFs will return empty tables.

Performance strategy for large documents (e.g. 100-page 10-K reports):
1. Quick-scan all pages via extract_text() to find financially relevant pages
2. Run the slow extract_tables() only on those pages
This reduces processing time from ~2min to ~10s on a typical annual report.
"""

import re
import pdfplumber
import pandas as pd
from pathlib import Path

# Keywords that indicate a page contains financial statements
FINANCIAL_PAGE_KEYWORDS = [
    "revenue", "net income", "gross profit", "operating income", "ebitda",
    "total assets", "total liabilities", "shareholders equity", "cash flow",
    "ingresos", "utilidad", "activos", "pasivos", "patrimonio", "flujo",
    "balance sheet", "income statement", "statement of operations",
    "estado de resultados", "estado de situacion", "balance general",
    # Numeric density indicator — pages with lots of numbers are financial
]

# Maximum pages to process (safety cap for extremely large documents)
MAX_PAGES = 120


def extract_from_pdf(file_path: Path) -> dict:
    """
    Extract tables and text from a PDF file.
    Uses a two-pass approach: scan for relevant pages first, then extract tables.

    Returns:
        {
            "tables": [pd.DataFrame, ...],
            "text_blocks": ["page text...", ...],
            "warning": str | None
        }
    """
    tables: list[pd.DataFrame] = []
    text_blocks: list[str] = []
    empty_table_pages = 0

    with pdfplumber.open(file_path) as pdf:
        total_pages = min(len(pdf.pages), MAX_PAGES)
        pages = pdf.pages[:total_pages]

        # Pass 1: quick text scan to identify financially relevant pages
        financial_page_indices = _find_financial_pages(pages)

        # If we found specific financial pages, only process those.
        # Otherwise fall back to processing all pages (small documents).
        pages_to_process = (
            [pages[i] for i in financial_page_indices]
            if financial_page_indices
            else pages
        )

        # Collect text from the first few pages for unit detection
        for page in pages[:5]:
            text = page.extract_text() or ""
            if text:
                text_blocks.append(text)

        # Pass 2: full table extraction on relevant pages only
        for page in pages_to_process:
            page_tables = page.extract_tables()

            if page_tables:
                for raw_table in page_tables:
                    clean_rows = [row for row in raw_table if any(cell for cell in row)]
                    if len(clean_rows) > 1:
                        df = pd.DataFrame(clean_rows[1:], columns=clean_rows[0])
                        tables.append(df)
            else:
                empty_table_pages += 1
                text = page.extract_text()
                if text:
                    text_blocks.append(text)

    warning = None
    processed = len(pages_to_process)
    if empty_table_pages > processed * 0.7:
        warning = (
            f"Tables could not be detected in most pages. "
            "This may be a scanned or image-based PDF. Results may be incomplete."
        )

    return {"tables": tables, "text_blocks": text_blocks, "warning": warning}


def _find_financial_pages(pages) -> list[int]:
    """
    Scan pages quickly via text extraction and return indices of pages
    that contain financial statement content.
    """
    financial_indices = []

    for i, page in enumerate(pages):
        text = (page.extract_text() or "").lower()
        if not text:
            continue

        # Check for financial keywords
        keyword_hits = sum(1 for kw in FINANCIAL_PAGE_KEYWORDS if kw in text)

        # Check for numeric density (financial pages have many numbers)
        numbers = re.findall(r"\b\d[\d,\.]+\b", text)
        number_density = len(numbers) / max(len(text.split()), 1)

        if keyword_hits >= 2 or number_density > 0.15:
            financial_indices.append(i)

    return financial_indices
