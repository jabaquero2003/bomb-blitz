export interface UploadResponse {
  session_id: string;
  filename: string;
  file_type: string;
  size_bytes: number;
  status: string;
}

export interface DetectedMetric {
  value: number | null;
  confidence: number; // 0.0 – 1.0
  raw_label: string;
  unit: string;
}

export interface AnalysisResult {
  session_id: string;
  filename: string;
  currency: string | null;
  unit: string;
  metrics: Record<string, DetectedMetric>;
  unmatched_rows: string[];
  processing_time_ms: number;
  warning: string | null;
}

// Human-readable labels for each metric key
export const METRIC_LABELS: Record<string, string> = {
  revenue: "Revenue",
  cost_of_sales: "Cost of Sales",
  gross_profit: "Gross Profit",
  operating_income: "Operating Income",
  ebitda: "EBITDA",
  net_income: "Net Income",
  cash_and_equivalents: "Cash & Equivalents",
  total_assets: "Total Assets",
  total_liabilities: "Total Liabilities",
  equity: "Equity",
  operating_cash_flow: "Operating Cash Flow",
  investing_cash_flow: "Investing Cash Flow",
  financing_cash_flow: "Financing Cash Flow",
};

// Category groupings for card colors
export const METRIC_CATEGORY: Record<string, "income" | "balance" | "cashflow"> = {
  revenue: "income",
  cost_of_sales: "income",
  gross_profit: "income",
  operating_income: "income",
  ebitda: "income",
  net_income: "income",
  cash_and_equivalents: "balance",
  total_assets: "balance",
  total_liabilities: "balance",
  equity: "balance",
  operating_cash_flow: "cashflow",
  investing_cash_flow: "cashflow",
  financing_cash_flow: "cashflow",
};
