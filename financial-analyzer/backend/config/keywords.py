# Central keyword registry for financial metric detection.
# Each key maps to a list of English and Spanish synonyms used for fuzzy matching.
# This file determines ~80% of detection accuracy — add more synonyms as needed.

METRIC_KEYWORDS: dict[str, list[str]] = {
    "revenue": [
        "revenue", "net revenue", "total revenue", "revenues", "total revenues",
        "sales", "net sales", "total sales", "total net sales",
        "ingresos", "ingresos netos", "ingresos totales", "ventas", "ventas netas",
        "ventas totales", "total de ingresos", "ingresos por ventas",
    ],
    "cost_of_sales": [
        "cost of sales", "cost of goods sold", "cogs", "cost of revenue",
        "cost of products sold", "cost of services",
        "costos de ventas", "costo de ventas", "costo de los bienes vendidos",
        "costo de productos vendidos", "costo de los productos",
    ],
    "gross_profit": [
        "gross profit", "gross margin", "gross income",
        "utilidad bruta", "ganancia bruta", "margen bruto", "resultado bruto",
    ],
    "operating_income": [
        "operating income", "operating profit", "income from operations",
        "operating earnings", "ebit", "earnings before interest and taxes",
        "utilidad operativa", "utilidad de operacion", "utilidad operacional",
        "resultado operativo", "resultado de operacion", "ganancia operativa",
        "ingresos de operacion",
    ],
    "ebitda": [
        "ebitda",
        "earnings before interest taxes depreciation and amortization",
        "earnings before interest, taxes, depreciation and amortization",
    ],
    "net_income": [
        "net income", "net profit", "net earnings", "profit for the period",
        "profit for the year", "net income attributable", "net loss",
        "utilidad neta", "ganancia neta", "resultado neto", "beneficio neto",
        "perdida neta", "utilidad del periodo", "utilidad del ejercicio",
        "resultado del periodo", "resultado del ejercicio",
    ],
    "cash_and_equivalents": [
        "cash and cash equivalents", "cash equivalents", "cash and short-term investments",
        "cash and bank balances",
        "efectivo y equivalentes", "efectivo y equivalentes de efectivo",
        "caja y equivalentes", "efectivo", "caja y bancos",
    ],
    "total_assets": [
        "total assets", "total asset",
        "activos totales", "total activos", "total de activos",
    ],
    "total_liabilities": [
        "total liabilities", "total liabilities and equity",
        "pasivos totales", "total pasivos", "total de pasivos",
        "total pasivos y patrimonio",
    ],
    "equity": [
        "total equity", "shareholders equity", "stockholders equity",
        "total shareholders equity", "total stockholders equity",
        "equity attributable", "owners equity",
        "patrimonio", "capital contable", "patrimonio neto",
        "capital y reservas", "total patrimonio", "patrimonio de los accionistas",
    ],
    "operating_cash_flow": [
        "cash from operating activities", "net cash from operating activities",
        "cash provided by operating activities", "operating activities",
        "net cash provided by operations",
        "flujos de operacion", "actividades de operacion",
        "flujos de efectivo de operacion", "efectivo generado por operaciones",
        "actividades operativas",
    ],
    "investing_cash_flow": [
        "cash from investing activities", "net cash from investing activities",
        "cash used in investing activities", "investing activities",
        "actividades de inversion", "flujos de inversion",
        "flujos de efectivo de inversion", "actividades de inversión",
    ],
    "financing_cash_flow": [
        "cash from financing activities", "net cash from financing activities",
        "cash used in financing activities", "financing activities",
        "actividades de financiamiento", "flujos de financiamiento",
        "flujos de efectivo de financiamiento", "actividades de financiacion",
    ],
}

# Unit scale keywords — used to detect if values are in thousands/millions/billions
UNIT_KEYWORDS = {
    "thousands": ["thousands", "in thousands", "miles", "en miles", "000s", "(000)"],
    "millions": ["millions", "in millions", "millones", "en millones", "mm"],
    "billions": ["billions", "in billions", "billones", "en billones"],
}

UNIT_MULTIPLIERS = {
    "units": 1,
    "thousands": 1_000,
    "millions": 1_000_000,
    "billions": 1_000_000_000,
}
