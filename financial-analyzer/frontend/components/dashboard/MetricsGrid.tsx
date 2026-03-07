import { AnalysisResult } from "@/types/financial";
import MetricCard from "./MetricCard";

interface MetricsGridProps {
  result: AnalysisResult;
}

// Display order for the cards
const METRIC_ORDER = [
  "revenue",
  "cost_of_sales",
  "gross_profit",
  "operating_income",
  "ebitda",
  "net_income",
  "cash_and_equivalents",
  "total_assets",
  "total_liabilities",
  "equity",
  "operating_cash_flow",
  "investing_cash_flow",
  "financing_cash_flow",
];

export default function MetricsGrid({ result }: MetricsGridProps) {
  const orderedKeys = [
    ...METRIC_ORDER.filter((k) => k in result.metrics),
    ...Object.keys(result.metrics).filter((k) => !METRIC_ORDER.includes(k)),
  ];

  if (orderedKeys.length === 0) {
    return (
      <div className="text-center py-10 text-slate-400">
        No financial metrics were detected in this document.
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
      {orderedKeys.map((key) => (
        <MetricCard key={key} metricKey={key} metric={result.metrics[key]} />
      ))}
    </div>
  );
}
