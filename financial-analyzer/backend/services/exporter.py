"""
Export module.
Converts the analysis result into a downloadable CSV or XLSX file.
"""

import io
import pandas as pd


# Human-readable labels for each metric key
METRIC_LABELS = {
    "revenue": "Revenue / Ingresos",
    "cost_of_sales": "Cost of Sales / Costos de Ventas",
    "gross_profit": "Gross Profit / Utilidad Bruta",
    "operating_income": "Operating Income / Utilidad Operativa",
    "ebitda": "EBITDA",
    "net_income": "Net Income / Utilidad Neta",
    "cash_and_equivalents": "Cash & Cash Equivalents / Efectivo",
    "total_assets": "Total Assets / Activos Totales",
    "total_liabilities": "Total Liabilities / Pasivos Totales",
    "equity": "Total Equity / Patrimonio",
    "operating_cash_flow": "Operating Cash Flow / Flujo Operativo",
    "investing_cash_flow": "Investing Cash Flow / Flujo de Inversión",
    "financing_cash_flow": "Financing Cash Flow / Flujo de Financiamiento",
}


def build_dataframe(analysis_result: dict) -> pd.DataFrame:
    """Convert the analysis result dict into a structured DataFrame."""
    metrics = analysis_result.get("metrics", {})
    unit = analysis_result.get("unit", "units")
    rows = []

    for metric_key, data in metrics.items():
        rows.append(
            {
                "Metric": METRIC_LABELS.get(metric_key, metric_key),
                "Value": data.get("value"),
                "Unit": unit,
                "Original Label": data.get("raw_label", ""),
                "Confidence": f"{data.get('confidence', 0) * 100:.0f}%",
            }
        )

    return pd.DataFrame(rows)


def to_csv(analysis_result: dict) -> bytes:
    """Return CSV bytes for the analysis result."""
    df = build_dataframe(analysis_result)
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    return buffer.getvalue().encode("utf-8")


def to_xlsx(analysis_result: dict) -> bytes:
    """Return XLSX bytes with basic formatting."""
    df = build_dataframe(analysis_result)
    buffer = io.BytesIO()

    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Financial Analysis")

        # Basic column width adjustment
        worksheet = writer.sheets["Financial Analysis"]
        for col in worksheet.columns:
            max_length = max(len(str(cell.value or "")) for cell in col)
            worksheet.column_dimensions[col[0].column_letter].width = min(
                max_length + 4, 60
            )

    return buffer.getvalue()
