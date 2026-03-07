"""
Normalizer module.
- Detects unit scale (units / thousands / millions / billions) from document text
- Applies scale multiplier to all detected metric values
- Returns the detected unit string for display in the UI
"""

import re
from config.keywords import UNIT_KEYWORDS, UNIT_MULTIPLIERS


def detect_unit(text_blocks: list[str], tables_text: str = "") -> str:
    """
    Scan text for unit scale declarations.
    Returns one of: "units", "thousands", "millions", "billions"
    """
    combined = " ".join(text_blocks) + " " + tables_text
    combined_lower = combined.lower()

    for unit_name, keywords in UNIT_KEYWORDS.items():
        for kw in keywords:
            if kw in combined_lower:
                return unit_name

    return "units"


def normalize_metrics(
    detected: dict,
    unit: str,
) -> dict:
    """
    Scale all metric values by the detected unit multiplier.
    Values stay as raw numbers (not pre-formatted) so the frontend can format them.
    """
    multiplier = UNIT_MULTIPLIERS.get(unit, 1)

    normalized = {}
    for metric_key, metric_data in detected.items():
        value = metric_data.get("value")
        normalized[metric_key] = {
            **metric_data,
            "value": value * multiplier if value is not None else None,
            "unit": unit,
        }

    return normalized


def extract_tables_text(tables) -> str:
    """Concatenate all table cell values into one string for unit detection."""
    parts = []
    for df in tables:
        parts.append(df.to_string(index=False))
    return " ".join(parts)
