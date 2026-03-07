"""
Financial metric detector.
Uses rapidfuzz for fuzzy string matching against the keyword registry in config/keywords.py.

Strategy (in priority order per row):
1. Exact substring match (highest confidence)
2. Fuzzy match via rapidfuzz token_set_ratio
3. Skip row if best score < CONFIDENCE_THRESHOLD

Each detected metric includes a confidence score (0.0–1.0) so the UI can
show warnings for low-confidence detections.
"""

import pandas as pd
from rapidfuzz import fuzz, process
from typing import Optional

from config.keywords import METRIC_KEYWORDS
from services.cleaner import parse_number

# Minimum similarity score (0–100 scale from rapidfuzz → converted to 0–1)
CONFIDENCE_THRESHOLD = 75  # out of 100


def detect_metrics(
    tables: list[pd.DataFrame],
    text_blocks: list[str],
) -> tuple[dict, list[str]]:
    """
    Scan all tables and text blocks to detect financial metrics.

    Returns:
        detected: {metric_key: {"value": float, "confidence": float, "raw_label": str}}
        unmatched_rows: list of row labels that were not matched to any metric
    """
    detected: dict[str, dict] = {}
    unmatched_rows: list[str] = []

    # Build a flat list of (label, value_str) candidates from all tables
    candidates = _extract_label_value_pairs(tables)

    # Also parse text blocks into candidates as a fallback
    if not candidates and text_blocks:
        candidates = _parse_text_blocks(text_blocks)

    for label, value_str in candidates:
        metric_key, confidence = _match_label(label)

        if metric_key is None:
            if label and label not in unmatched_rows:
                unmatched_rows.append(label)
            continue

        value = parse_number(value_str) if value_str else None

        # Keep the highest-confidence match for each metric
        if metric_key not in detected or confidence > detected[metric_key]["confidence"]:
            detected[metric_key] = {
                "value": value,
                "confidence": round(confidence / 100, 4),
                "raw_label": label,
            }

    return detected, unmatched_rows[:50]  # cap unmatched list for API response


def _extract_label_value_pairs(
    tables: list[pd.DataFrame],
) -> list[tuple[str, str]]:
    """
    Extract (label, value) pairs from DataFrames.
    Handles two layouts:
    - Multi-column: first cell = label, last numeric cell = value
    - Single-column: entire row is one string like "Total net sales $ 416,161 ..."
      → split by regex to separate label from first number found
    """
    pairs = []

    for df in tables:
        if df.empty:
            continue

        if df.shape[1] >= 2:
            # Normal multi-column table
            for _, row in df.iterrows():
                cells = [str(c).strip() for c in row]
                label = next((c for c in cells if c), "")
                if not label:
                    continue
                value_str = ""
                for cell in reversed(cells[1:]):
                    if _looks_like_number(cell):
                        value_str = cell
                        break
                pairs.append((label, value_str))
        else:
            # Single-column table — parse each cell as a combined label+value string
            for _, row in df.iterrows():
                cell_text = str(row.iloc[0]).strip()
                if not cell_text:
                    continue
                label, value_str = _split_label_value(cell_text)
                if label:
                    pairs.append((label, value_str))

    return pairs


def _split_label_value(text: str) -> tuple[str, str]:
    """
    Split a combined label+value string into (label, first_value).
    Example: "Total net sales $ 416,161 6 % $ 391,035"  →  ("Total net sales", "416161")
    Example: "Total gross margin $ 195,201 $ 180,683"   →  ("Total gross margin", "195201")
    """
    import re

    # Find the position of the first number (with optional $ prefix)
    match = re.search(r"[\$\(]?\s*(\d[\d,\.]+)", text)
    if not match:
        return text.strip(), ""

    # Everything before the first number = label
    label = text[: match.start()].strip().rstrip("$").strip()
    value_str = match.group(1)  # first number found

    return label, value_str


def _parse_text_blocks(text_blocks: list[str]) -> list[tuple[str, str]]:
    """
    Parse raw text lines into (label, value) pairs as a fallback for PDFs
    where table extraction returned nothing.
    Splits on 2+ spaces or tabs to separate label from value.
    """
    import re
    pairs = []
    for block in text_blocks:
        for line in block.splitlines():
            parts = re.split(r"\s{2,}|\t", line.strip())
            if len(parts) >= 2:
                label = parts[0].strip()
                value_str = parts[-1].strip()
                pairs.append((label, value_str))
    return pairs


def _match_label(label: str) -> tuple[Optional[str], float]:
    """
    Match a label string against all keyword lists.
    Returns (metric_key, score) or (None, 0) if no match above threshold.
    """
    label_lower = label.lower().strip()

    # 1. Exact substring match — high confidence
    for metric_key, keywords in METRIC_KEYWORDS.items():
        for kw in keywords:
            if kw in label_lower or label_lower in kw:
                # Score 95 for substring match (not 100 to allow fuzzy to beat it
                # only if a much better match exists)
                return metric_key, 95.0

    # 2. Fuzzy match across all keywords
    best_key = None
    best_score = 0.0

    for metric_key, keywords in METRIC_KEYWORDS.items():
        result = process.extractOne(
            label_lower,
            keywords,
            scorer=fuzz.token_set_ratio,
        )
        if result and result[1] > best_score:
            best_score = result[1]
            best_key = metric_key

    if best_score >= CONFIDENCE_THRESHOLD:
        return best_key, best_score

    return None, 0.0


def _looks_like_number(s: str) -> bool:
    """Quick check if a string could be a financial number."""
    import re
    # Remove common number formatting before checking
    cleaned = re.sub(r"[$€£¥,\s]", "", s).strip("()")
    try:
        float(cleaned)
        return True
    except ValueError:
        return False
